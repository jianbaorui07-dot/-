# 双人普通话合成样音

这段 13.1 秒的同事对白用 Kokoro v1.1 中文模型的两个内置声线在 CPU 上生成。说话人先问封面是否确认，另一人先确认，再交代提前通过和下一步。 [试听 MP3](../assets/mandarin-dialogue-demo.mp3) · [原稿和生成参数](../assets/mandarin-dialogue-demo.json)

## 比较回答的起音

固定问句和答句的音频，试两次拼接。第一条照时间表接入，第二条把答句及后续语段整体推迟 500 毫秒。先分别复述「确认了什么」和「接下来发给谁」，再对照问句收尾和「对」的起音。记录两条里哪一条听上去像在回应同一问题，或两条都能接上。

| 拼接版本 | 自动测到的问答间低能量窗口 | 时长 |
| --- | --- | --- |
| 成品基线 | 2.34–2.62 秒 | 0.28 秒 |
| 回答晚 500 毫秒 | 2.34–3.12 秒 | 0.78 秒 |

用同一批经过电平调整的干声和 `place-narration.py` 拼接。上表由 `delivery-profile.py --min-gap 0.14` 对两条 WAV 测出。SenseVoice 对导出的 MP3 做整段自动转写，`review-copy.py` 核对通过，「确认」「没想到」「预览文件」「小周」均与原稿一致，标点在校对时归一化。轻量 Zipformer 在分段识别时对个别字有分歧。两条的接话偏好待普通话听者评估。

交付 MP3 为单声道 24 kHz，64 kb/s，SHA-256 为 `3daee6fe2c60944b6f74e69ce14e32ae8b8af2f945b86c001c9dd7dc18a024f7`。PCM 基线的测量峰值为 −3.64 dBFS。

## 重新生成

从仓库根目录运行。安装 Python 包 `sherpa-onnx==1.13.8` 和 `numpy`，系统使用 FFmpeg。解压官方 `kokoro-int8-multi-lang-v1_1.tar.bz2`，把 `MANDARIN_KOKORO_DIR` 指向解压后的模型目录。使用的发布包 SHA-256 为 `259c9c8bc906d6078e4e0570421885dabb68b539c2f970fcbb890a58eeaf3e9c`，随包许可为 Apache 2.0。 [官方模型下载](https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/kokoro-int8-multi-lang-v1_1.tar.bz2) · [声线编号](https://k2-fsa.github.io/sherpa/onnx/tts/all/Chinese-English/kokoro-multi-lang-v1_1.html)

~~~bash
export MANDARIN_SKILL_DIR="$PWD/skills/natural-speech-director"
export MANDARIN_DEMO_DIR="$(mktemp -d)"
export MANDARIN_KOKORO_DIR=/path/to/kokoro-int8-multi-lang-v1_1
cp "$MANDARIN_SKILL_DIR/assets/${MANDARIN_DEMO_PLAN:-mandarin-dialogue-demo.json}" "$MANDARIN_DEMO_DIR/plan.json"

python - <<'PY'
import json
import os
from pathlib import Path
import subprocess

import sherpa_onnx as sherpa

model_dir = Path(os.environ["MANDARIN_KOKORO_DIR"])
work_dir = Path(os.environ["MANDARIN_DEMO_DIR"])

def model_file(name):
    return str(model_dir / name)

tts = sherpa.OfflineTts(sherpa.OfflineTtsConfig(
    model=sherpa.OfflineTtsModelConfig(
        kokoro=sherpa.OfflineTtsKokoroModelConfig(
            model=model_file("model.int8.onnx"),
            voices=model_file("voices.bin"),
            tokens=model_file("tokens.txt"),
            data_dir=model_file("espeak-ng-data"),
            dict_dir=model_file("dict"),
            lexicon=",".join(map(model_file, ("lexicon-us-en.txt", "lexicon-zh.txt"))),
        ),
        num_threads=2,
        provider="cpu",
    ),
    rule_fsts=",".join(map(model_file, ("phone-zh.fst", "date-zh.fst", "number-zh.fst"))),
    silence_scale=0.24,
))

plan = json.loads((work_dir / "plan.json").read_text(encoding="utf-8"))
for cue in plan["cues"]:
    text = cue["text"].replace("？", "?")
    audio = tts.generate(text, sid=cue["sid"], speed=cue["speed"])
    raw = work_dir / f'{cue["id"]}-raw.wav'
    if not audio.samples or not sherpa.write_wave(str(raw), audio.samples, audio.sample_rate):
        raise RuntimeError(f'合成失败 {cue["id"]}')
    subprocess.run([
        "ffmpeg", "-v", "error", "-n", "-i", str(raw),
        "-af", f'volume={cue["gain_db"]}dB', "-c:a", "pcm_s16le",
        str(work_dir / cue["wav"]),
    ], check=True)

comparison = plan.get("comparison", {"cue_id": "answer", "extra_gap_ms": 500})
cue = next(cue for cue in plan["cues"] if cue["id"] == comparison["cue_id"])
cue["gap_before_ms"] += comparison["extra_gap_ms"]
(work_dir / "plan-later.json").write_text(json.dumps(plan, ensure_ascii=False), encoding="utf-8")
PY

python "$MANDARIN_SKILL_DIR/scripts/place-narration.py" "$MANDARIN_DEMO_DIR/plan.json" \
  --out "$MANDARIN_DEMO_DIR/baseline.wav"
python "$MANDARIN_SKILL_DIR/scripts/place-narration.py" "$MANDARIN_DEMO_DIR/plan-later.json" \
  --out "$MANDARIN_DEMO_DIR/later.wav"
ffmpeg -v error -n -i "$MANDARIN_DEMO_DIR/baseline.wav" -c:a libmp3lame -b:a 64k \
  -map_metadata -1 "$MANDARIN_DEMO_DIR/baseline.mp3"
~~~

复跑时分别检查成品可解码、稿件对应和问答起音窗口。校验值对应仓库里这次交付的 MP3。
