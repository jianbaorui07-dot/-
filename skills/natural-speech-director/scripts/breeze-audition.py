#!/usr/bin/env python3
"""Run controlled same-text auditions on a running Breeze TTS 2 service."""

import argparse
from http.client import HTTPConnection, HTTPException
import json
import math
from pathlib import Path
import re
import uuid
import wave


SAMPLE_RATE = 24_000


def read_plan(path):
    plan = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(plan, dict):
        raise ValueError("试音计划需要是 JSON 对象")
    text = plan.get("text")
    if not isinstance(text, str) or not text.strip():
        raise ValueError("试音计划需要完整台词")
    takes = plan.get("takes")
    if not isinstance(takes, dict) or not takes:
        raise ValueError("takes 需要至少一个编号与对应导演提示")
    seen = set()
    for name, instruction in takes.items():
        if not re.fullmatch(r"[\w-]+", name) or name.casefold() in seen:
            raise ValueError(f"试音编号无效或重复 {name}")
        if not isinstance(instruction, str) or not instruction.strip():
            raise ValueError(f"试音 {name} 需要明确的导演提示")
        seen.add(name.casefold())
    seed = plan.get("seed", 42)
    scale = plan.get("cfg_scale", 4)
    if type(seed) is not int or not 0 <= seed < 2**32:
        raise ValueError("seed 需要是 0 到 4294967295 的整数")
    if type(scale) not in (int, float) or not math.isfinite(scale) or scale <= 0:
        raise ValueError("cfg_scale 需要是有限正数")
    fields = {"text": text, "seed": str(seed), "cfg_scale": str(scale)}
    reference = None
    if "ref_audio" in plan or "ref_text" in plan:
        filename, transcript = plan.get("ref_audio"), plan.get("ref_text")
        if not isinstance(filename, str) or not filename.strip() or not isinstance(transcript, str) or not transcript.strip():
            raise ValueError("参考音频与逐字转写需要一起提供")
        source = path.parent / filename
        if not source.is_file() or source.stat().st_size == 0:
            raise ValueError(f"参考音频缺失或为空 {source}")
        fields["ref_text"] = transcript
        suffix = source.suffix if re.fullmatch(r"\.[A-Za-z0-9]+", source.suffix) else ""
        reference = (source, "reference" + suffix)
    return fields, reference, takes


def check_plan_directory(directory):
    plans = sorted(directory.glob("*-audition.json"))
    if not plans:
        raise ValueError(f"没有找到同稿计划 {directory}")
    take_count = 0
    for plan in plans:
        try:
            _, _, takes = read_plan(plan)
        except (OSError, ValueError) as error:
            raise ValueError(f"{plan.name} 校验失败。{error}") from error
        take_count += len(takes)
    return {"plan_count": len(plans), "take_count": take_count, "sample_rate": SAMPLE_RATE}


def request_audio(port, fields, reference):
    boundary = uuid.uuid4().hex
    parts = []
    for name, value in fields.items():
        head = f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n'
        parts.extend([head.encode("ascii"), value.encode("utf-8"), b"\r\n"])
    if reference is not None:
        name, audio = reference
        head = (
            f'--{boundary}\r\nContent-Disposition: form-data; name="ref_audio"; filename="{name}"\r\n'
            "Content-Type: application/octet-stream\r\n\r\n"
        )
        parts.extend([head.encode("ascii"), audio, b"\r\n"])
    parts.append(f"--{boundary}--\r\n".encode("ascii"))

    connection = HTTPConnection("127.0.0.1", port, timeout=120)
    try:
        connection.request("POST", "/v1/audio/speech", body=b"".join(parts), headers={
            "Content-Type": f"multipart/form-data; boundary={boundary}",
            "Accept": "audio/pcm",
        })
        response = connection.getresponse()
        if response.status != 200:
            raise ValueError(f"Breeze 请求返回 HTTP {response.status}")
        if response.getheader("X-Sample-Rate") != str(SAMPLE_RATE) or response.getheader("X-Sample-Format") != "s16le":
            raise ValueError("Breeze 返回的音频格式与 24 kHz s16le 不一致")
        pcm = response.read()
    finally:
        connection.close()
    if not pcm or len(pcm) % 2:
        raise ValueError("Breeze 返回的音频为空或采样不完整")
    return pcm


def write_take(path, pcm):
    with path.open("xb") as output:
        try:
            with wave.open(output, "wb") as wav:
                wav.setnchannels(1)
                wav.setsampwidth(2)
                wav.setframerate(SAMPLE_RATE)
                wav.writeframes(pcm)
        except BaseException:
            output.close()
            path.unlink(missing_ok=True)
            raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path, help="同稿试音计划 JSON，或供 --check 批量核对的计划目录")
    parser.add_argument("--port", type=int, default=7860, help="运行 Breeze 的本机端口")
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--check", action="store_true", help="检查计划，随后退出")
    action.add_argument("--out-dir", type=Path, help="试音 WAV 的目标目录")
    args = parser.parse_args()
    try:
        if args.check and args.plan.is_dir():
            print(json.dumps(check_plan_directory(args.plan), ensure_ascii=False))
            return
        fields, reference_path, takes = read_plan(args.plan)
        if args.check:
            print(json.dumps({"takes": list(takes), "sample_rate": SAMPLE_RATE}, ensure_ascii=False))
            return
        if not 0 < args.port < 65536:
            raise ValueError("端口需要在 1 到 65535 之间")
        targets = {name: args.out_dir / f"{name}.wav" for name in takes}
        for target in targets.values():
            if target.exists() or target.is_symlink():
                raise FileExistsError(f"试音已存在 {target}")
        reference = None
        if reference_path is not None:
            source, filename = reference_path
            reference = (filename, source.read_bytes())
        for name, instruction in takes.items():
            try:
                pcm = request_audio(args.port, {**fields, "instruction": instruction}, reference)
                args.out_dir.mkdir(parents=True, exist_ok=True)
                write_take(targets[name], pcm)
            except (OSError, ValueError, HTTPException, wave.Error) as error:
                raise ValueError(f"试音 {name} 失败。{error}") from error
            print(json.dumps({"take": name, "wav": str(targets[name]),
                              "duration_s": round(len(pcm) / (2 * SAMPLE_RATE), 3)}, ensure_ascii=False), flush=True)
    except (OSError, ValueError, OverflowError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
