"""Locate timing, pitch, and level review points in an existing voice recording."""
import argparse
import json
from pathlib import Path
import subprocess

import numpy as np


SAMPLE_RATE = 16000


def decode(source, start, duration, channel=None):
    command = ["ffmpeg", "-v", "error", "-nostdin", "-ss", str(start), "-i", str(source)]
    if duration is not None:
        command.extend(["-t", str(duration)])
    command.extend(["-map", "0:a:0"])
    if channel is not None:
        probe = subprocess.run([
            "ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries",
            "stream=channels", "-of", "csv=p=0", "-i", str(source),
        ], capture_output=True, text=True, check=False)
        if probe.returncode:
            raise ValueError(probe.stderr.strip())
        count = probe.stdout.strip()
        if not count.isdecimal():
            raise ValueError("The first audio stream has no readable channel count")
        if not 0 <= channel < int(count):
            raise ValueError(f"channel must be between 0 and {int(count) - 1} for this audio stream")
        command.extend(["-af", f"pan=mono|c0=c{channel}"])
    command.extend([
        "-ac", "1", "-ar", str(SAMPLE_RATE),
        "-c:a", "pcm_s16le", "-f", "s16le", "pipe:1",
    ])
    result = subprocess.run(command, capture_output=True, check=False)
    if result.returncode:
        raise ValueError(result.stderr.decode("utf-8", errors="replace").strip())
    return np.frombuffer(result.stdout, dtype="<i2").astype(np.float32) / 32768.0


def windows(signal, width_ms, hop_ms):
    width = round(SAMPLE_RATE * width_ms / 1000)
    hop = round(SAMPLE_RATE * hop_ms / 1000)
    return np.lib.stride_tricks.sliding_window_view(signal, width)[::hop]


def level_profile(signal):
    magnitude = np.abs(signal)
    peak = float(np.max(magnitude))
    return {
        "analysis_peak_dbfs": round(float(20 * np.log10(peak)), 2) if peak else None,
        "near_full_scale_samples": int(np.count_nonzero(magnitude >= 0.999)),
    }


def pause_profile(signal, start, min_gap, gate=None):
    step = 0.010
    frame_duration = 0.025
    energy = np.sqrt(np.mean(windows(signal, 25, 10) ** 2, axis=1))
    levels = 20 * np.log10(np.maximum(energy, 1e-5))
    if gate is None:
        gate = max(-46.0, float(np.percentile(levels, 85)) - 19.0)
    active = np.flatnonzero(levels >= gate)
    profile = {
        "energy_gate_dbfs": round(gate, 1),
        "leading_low_energy_s": None,
        "trailing_low_energy_s": None,
        "internal_gaps": [],
    }
    if not len(active):
        return profile

    last_frame_end = active[-1] * step + frame_duration
    profile["leading_low_energy_s"] = round(active[0] * step, 3)
    profile["trailing_low_energy_s"] = round(max(0, len(signal) / SAMPLE_RATE - last_frame_end), 3)

    # Count internal energy gaps with active frames on both sides.
    jumps = np.flatnonzero(np.diff(active) > 1)
    gaps = profile["internal_gaps"]
    for index in jumps:
        left, right = active[index:index + 2]
        quiet = (right - left - 1) * step
        if quiet >= min_gap:
            gaps.append({
                "start_s": round(start + (left + 1) * step, 3),
                "end_s": round(start + right * step, 3),
                "duration_s": round(quiet, 3),
            })
    return profile


def pitch_profile(signal):
    frames = windows(signal, 40, 18)
    energy = np.sqrt(np.mean(frames ** 2, axis=1))
    gate = max(0.014, float(np.percentile(energy, 90)) * 0.23)
    first_lag = int(SAMPLE_RATE / 440)
    last_lag = int(SAMPLE_RATE / 75)
    pitches = []

    for frame in frames[energy >= gate]:
        centered = frame - np.mean(frame)
        correlation = np.fft.irfft(
            np.abs(np.fft.rfft(centered, 2 * len(centered))) ** 2
        )
        if correlation[0] == 0:
            continue
        peaks = first_lag + np.flatnonzero(
            (correlation[first_lag:last_lag] >= correlation[first_lag - 1:last_lag - 1])
            & (correlation[first_lag:last_lag] >= correlation[first_lag + 1:last_lag + 1])
        )
        if not len(peaks):
            continue
        best = max(correlation[peaks])
        if best / correlation[0] >= 0.44:
            lag = peaks[np.flatnonzero(correlation[peaks] >= best * 0.92)[0]]
            pitches.append(SAMPLE_RATE / lag)

    if len(pitches) < 12:
        return {"pitch_frames": len(pitches), "pitch_span_semitones": None}
    low, high = np.percentile(pitches, [10, 90])
    return {
        "pitch_frames": len(pitches),
        "pitch_span_semitones": round(float(12 * np.log2(high / low)), 2),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--start", type=float, default=0.0)
    parser.add_argument("--duration", type=float)
    parser.add_argument("--min-gap", type=float, default=0.14)
    parser.add_argument("--channel", type=int, help="analyze one channel of the first audio stream, starting at 0")
    parser.add_argument(
        "--energy-gate-dbfs", type=float,
        help="use a fixed low-energy threshold across recordings instead of adapting to each recording",
    )
    args = parser.parse_args()
    if args.start < 0 or args.min_gap <= 0 or (args.duration is not None and args.duration <= 0):
        parser.error("start must be nonnegative and duration/min-gap must be positive")
    if args.energy_gate_dbfs is not None and not -100 <= args.energy_gate_dbfs <= 0:
        parser.error("energy-gate-dbfs must be between -100 and 0")

    try:
        signal = decode(args.source, args.start, args.duration, args.channel)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    if len(signal) < SAMPLE_RATE // 4:
        parser.error("At least 0.25 seconds of readable audio is required")

    print(json.dumps({
        "file": args.source.name,
        "start_s": args.start,
        "duration_s": round(len(signal) / SAMPLE_RATE, 3),
        **({"channel_index": args.channel} if args.channel is not None else {}),
        **level_profile(signal),
        **pause_profile(signal, args.start, args.min_gap, args.energy_gate_dbfs),
        **pitch_profile(signal),
        "note": "These are review points from decoded mono audio. Check the original track for clipping, music, and overlapping speakers.",
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
