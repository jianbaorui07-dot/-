#!/usr/bin/env python3
"""Place reviewed Mandarin speech clips in order or at fixed video cue times."""

import argparse
import json
from pathlib import Path
import subprocess
import wave


SAMPLE_RATE = 24_000
BYTES_PER_SAMPLE = 2
SAMPLES_PER_MS = SAMPLE_RATE // 1000


def read_pcm(path):
    if not path.is_file():
        raise ValueError(f"找不到选定的音频 {path}")
    command = [
        "ffmpeg", "-v", "error", "-nostdin", "-i", str(path),
        "-map", "0:a:0", "-ac", "1", "-ar", str(SAMPLE_RATE),
        "-c:a", "pcm_s16le", "-f", "s16le", "pipe:1",
    ]
    result = subprocess.run(command, capture_output=True, check=False)
    if result.returncode:
        detail = result.stderr.decode("utf-8", errors="replace").strip()
        raise ValueError(f"无法读取选定的音频 {path}。{detail}")
    if not result.stdout or len(result.stdout) % BYTES_PER_SAMPLE:
        raise ValueError(f"选定的音频没有完整的采样 {path}")
    return result.stdout


def time_samples(value, label):
    if type(value) is not int or value < 0:
        raise ValueError(f"{label} 需要是非负整数毫秒")
    return value * SAMPLES_PER_MS


def build_track(plan, base_dir):
    if not isinstance(plan, dict):
        raise ValueError("旁白时间表需要是 JSON 对象")
    cues = plan.get("cues")
    if not isinstance(cues, list) or not cues:
        raise ValueError("旁白时间表需要至少一条已选音频")
    fixed = "duration_ms" in plan
    duration = time_samples(plan["duration_ms"], "duration_ms") if fixed else None

    cursor = 0
    track = bytearray()
    placements = []
    for number, cue in enumerate(cues, start=1):
        if not isinstance(cue, dict):
            raise ValueError(f"第 {number} 条旁白需要是 JSON 对象")
        name = cue.get("id", str(number))
        filename = cue.get("wav")
        if not isinstance(filename, str) or not filename.strip():
            raise ValueError(f"旁白 {name} 缺少音频路径 wav")

        if fixed:
            if "gap_before_ms" in cue:
                raise ValueError(f"旁白 {name} 请用 start_ms 指定固定的入点")
            start = time_samples(cue.get("start_ms"), f"{name} 的 start_ms")
            end = time_samples(cue.get("end_ms"), f"{name} 的 end_ms")
            if not start < end <= duration:
                raise ValueError(f"旁白 {name} 的时间窗需要在成片时长内")
        else:
            if "start_ms" in cue or "end_ms" in cue:
                raise ValueError(f"旁白 {name} 使用固定时间窗时需要提供 duration_ms")
            start = cursor + time_samples(cue.get("gap_before_ms", 0), f"{name} 的 gap_before_ms")

        if start < cursor:
            overlap_ms = (cursor - start) / SAMPLES_PER_MS
            raise ValueError(f"旁白 {name} 与前一句重叠 {overlap_ms:.1f} 毫秒")

        pcm = read_pcm(base_dir / filename)
        source_end = start + len(pcm) // BYTES_PER_SAMPLE
        if fixed and source_end > end:
            extra_ms = (source_end - end) / SAMPLES_PER_MS
            raise ValueError(f"旁白 {name} 超出原时间窗 {extra_ms:.1f} 毫秒，请复听尾字并调整这句")
        track.extend(bytes((start - cursor) * BYTES_PER_SAMPLE))
        track.extend(pcm)
        placements.append({
            "id": name,
            "clip_start_ms": round(start / SAMPLES_PER_MS, 3),
            "clip_end_ms": round(source_end / SAMPLES_PER_MS, 3),
            "gap_before_clip_ms": round((start - cursor) / SAMPLES_PER_MS, 3),
        })
        cursor = source_end

    if fixed:
        track.extend(bytes((duration - cursor) * BYTES_PER_SAMPLE))
    return track, placements


def write_wave(output, track):
    with wave.open(output, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(BYTES_PER_SAMPLE)
        wav.setframerate(SAMPLE_RATE)
        wav.writeframes(track)


def save_wave(path, track):
    with path.open("xb") as output:
        try:
            write_wave(output, track)
        except BaseException:
            output.close()
            path.unlink(missing_ok=True)
            raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path, help="已听审的片段与时间表 JSON")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="只检查音频和时间窗")
    mode.add_argument("--out", type=Path, help="将完整旁白轨写到一个新的 WAV 文件")
    args = parser.parse_args()
    try:
        plan = json.loads(args.plan.read_text(encoding="utf-8-sig"))
        track, placements = build_track(plan, args.plan.parent)
        if args.out is not None:
            save_wave(args.out, track)
    except (OSError, ValueError, wave.Error) as error:
        parser.error(str(error))

    print(json.dumps({
        "duration_ms": round(len(track) / BYTES_PER_SAMPLE / SAMPLES_PER_MS, 3),
        "sample_rate": SAMPLE_RATE,
        "cues": placements,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
