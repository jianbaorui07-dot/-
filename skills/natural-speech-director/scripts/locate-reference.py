"""Locate an existing publisher reference clip by waveform in a longer recording."""

import argparse
import json
import math
from pathlib import Path
import subprocess
import tempfile

import numpy as np


SAMPLE_RATE = 8000
SAMPLE_BYTES = 4


def decode_command(source, start=0.0, duration=None, channel=None):
    command = ["ffmpeg", "-v", "error", "-nostdin"]
    if start:
        command.extend(["-ss", str(start)])
    command.extend(["-i", str(source)])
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
            raise ValueError(f"{source.name} has no readable channel count on the first audio stream")
        if not 0 <= channel < int(count):
            raise ValueError(f"{source.name}: channel must be between 0 and {int(count) - 1}")
        command.extend(["-af", f"pan=mono|c0=c{channel}"])
    return command + ["-ac", "1", "-ar", str(SAMPLE_RATE), "-f", "f32le", "pipe:1"]


def best_match(stream, reference):
    width = len(reference)
    reference = reference - reference.mean()
    ref_power = np.dot(reference, reference)

    block_size = max(30 * SAMPLE_RATE, width)
    overlap = np.frombuffer(stream.read((width - 1) * SAMPLE_BYTES), dtype="<f4")
    scanned = len(overlap)
    best_index = 0
    best_score = -np.inf
    for block in iter(lambda: stream.read(block_size * SAMPLE_BYTES), b""):
        segment = np.concatenate((overlap, np.frombuffer(block, dtype="<f4"))).astype(np.float64)
        scanned += len(block) // SAMPLE_BYTES
        fft_size = 1 << (len(segment) + width - 2).bit_length()
        cross = np.fft.irfft(
            np.fft.rfft(segment, n=fft_size) * np.fft.rfft(reference[::-1], n=fft_size)
        )[width - 1:len(segment)]

        running_sum = np.cumsum(np.r_[0.0, segment])
        sums = running_sum[width:] - running_sum[:-width]
        running_power = np.cumsum(np.r_[0.0, segment**2])
        power = running_power[width:] - running_power[:-width] - sums**2 / width
        normalization = np.sqrt(np.maximum(power, 0) * ref_power)
        scores = np.divide(cross, normalization, out=np.full_like(cross, -np.inf), where=normalization > 0)
        index = int(np.argmax(scores))
        if scores[index] > best_score:
            best_index = scanned - len(segment) + index
            best_score = scores[index]
        overlap = segment[-(width - 1):].astype("<f4")

    if scanned < width:
        raise ValueError("the decoded search window is shorter than the reference")
    if not np.isfinite(best_score):
        raise ValueError("no waveform variation in the search window")
    return best_index, float(np.clip(best_score, -1.0, 1.0)), scanned


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="longer recording or video")
    parser.add_argument("reference", type=Path, help="existing comparison excerpt")
    parser.add_argument("--start", type=float, default=0.0, help="search start in seconds")
    parser.add_argument("--duration", type=float, help="how many seconds to search")
    parser.add_argument("--source-channel", type=int, help="channel of the first source audio stream, starting at 0")
    parser.add_argument("--reference-channel", type=int, help="channel of the first reference audio stream, starting at 0")
    args = parser.parse_args()
    if not math.isfinite(args.start) or args.start < 0:
        parser.error("start must be nonnegative and finite")
    if args.duration is not None and (not math.isfinite(args.duration) or args.duration <= 0):
        parser.error("duration must be positive and finite")

    try:
        result = subprocess.run(
            decode_command(args.reference, channel=args.reference_channel), capture_output=True, check=False,
        )
        if result.returncode:
            parser.error(result.stderr.decode("utf-8", errors="replace").strip())
        reference = np.frombuffer(result.stdout, dtype="<f4").astype(np.float64)
        if len(reference) < SAMPLE_RATE // 10 or not np.isfinite(reference).all():
            parser.error("reference must contain at least 0.1 seconds of finite decoded audio")
        if np.ptp(reference) == 0:
            parser.error("reference has no waveform variation")
        with tempfile.TemporaryFile() as errors, subprocess.Popen(
            decode_command(args.source, args.start, args.duration, args.source_channel),
            stdout=subprocess.PIPE, stderr=errors,
        ) as process:
            scan_error = None
            try:
                index, score, scanned = best_match(process.stdout, reference)
            except ValueError as error:
                process.stdout.close()
                scan_error = error
            if process.wait() != 0:
                errors.seek(0)
                parser.error(errors.read().decode("utf-8", errors="replace").strip())
            if scan_error is not None:
                raise scan_error
    except (OSError, ValueError) as error:
        parser.error(str(error))

    print(json.dumps({
        "source": args.source.name,
        "reference": args.reference.name,
        **({"source_channel_index": args.source_channel} if args.source_channel is not None else {}),
        **({"reference_channel_index": args.reference_channel} if args.reference_channel is not None else {}),
        "search_start_s": args.start,
        "searched_duration_s": round(scanned / SAMPLE_RATE, 6),
        "reference_duration_s": round(len(reference) / SAMPLE_RATE, 6),
        "candidate_start_s": round(args.start + index / SAMPLE_RATE, 6),
        "waveform_correlation": round(score, 6),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
