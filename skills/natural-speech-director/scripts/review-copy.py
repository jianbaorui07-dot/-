#!/usr/bin/env python3
"""Review approved copy against a transcript or a prepared Breeze input."""

import argparse
import difflib
import json
from pathlib import Path
import re
import unicodedata


PAUSE_MARKS = re.compile(r"[\s,、。.!?;:…“”‘’「」『』《》()]+")
BREEZE_EVENT_TAGS = re.compile(
    r"\[(?:笑|咳嗽|清嗓子|叹气)\]|\((?:laugh|cough|clears throat|sigh)\)"
)
TOKEN_CHAR = r"A-Za-z0-9_.:+%/,~−–—±\-"


def strip_pause(match):
    start, end = match.span()
    text = match.string
    if 0 < start and end < len(text):
        left, right = text[start - 1], text[end]
        if all(char.isascii() and char.isalnum() for char in (left, right)):
            # Keep decimals, separators and boundaries inside numbers or names.
            return match.group().strip() or " "
    marks = match.group()
    if end < len(text) and text[end] in "0123456789" and marks.endswith(".") and marks.strip() == ".":
        # A leading decimal point can follow Chinese text or a minus sign.
        return "."
    return ""


def normalize_copy(text):
    return PAUSE_MARKS.sub(strip_pause, unicodedata.normalize("NFKC", text))


def reading_pattern(text):
    # Match full number/model tokens, for example 3.5% outside of 13.5%.
    pattern = re.escape(text)
    if re.fullmatch(f"[{TOKEN_CHAR}]", text[0]):
        pattern = f"(?<![{TOKEN_CHAR}]){pattern}"
    if re.fullmatch(f"[{TOKEN_CHAR}]", text[-1]):
        pattern = f"{pattern}(?![{TOKEN_CHAR}])"
    return pattern


def reading_normalizer(approved, readings):
    if not isinstance(readings, dict) or not readings:
        raise ValueError("读音表需要是非空 JSON 对象，键为写法，值为已确定的读法")

    lookup = {}
    for written, spoken in readings.items():
        if not isinstance(written, str) or not isinstance(spoken, str):
            raise ValueError("读音表的写法和读法需要是字符串")
        source, target = normalize_copy(written), normalize_copy(spoken)
        if not source or not target:
            raise ValueError("读音表的写法和读法都需要有内容")
        if not re.search(reading_pattern(source), approved):
            raise ValueError(f"原稿里未找到完整写法 {written}")
        for token in (source, target):
            if token in lookup and lookup[token] != target:
                raise ValueError(f"读音表中 {written} 的两种写法指向了不同读法")
            lookup[token] = target
    forms = sorted(lookup, key=len, reverse=True)
    pattern = re.compile("|".join(reading_pattern(form) for form in forms))
    return lambda text: pattern.sub(lambda match: lookup[match.group()], text)


def compare_copy(approved, transcript, focus_terms, readings=None):
    expected = normalize_copy(approved)
    observed = normalize_copy(transcript)
    if not expected:
        raise ValueError("核准台词为空。")
    if readings is not None:
        apply_readings = reading_normalizer(expected, readings)
        expected = apply_readings(expected)
        observed = apply_readings(observed)

    focus = []
    for term in focus_terms:
        key = normalize_copy(term)
        if readings is not None:
            key = apply_readings(key)
        expected_count = expected.count(key) if key else 0
        if not expected_count:
            raise ValueError(f"重点词未出现在核准台词中：{term}")
        observed_count = observed.count(key)
        focus.append({
            "term": term,
            "approved_count": expected_count,
            "transcript_count": observed_count,
            "review": expected_count != observed_count,
        })

    matcher = difflib.SequenceMatcher(None, expected, observed, autojunk=False)
    changes = []
    for operation, i1, i2, j1, j2 in matcher.get_opcodes():
        if operation == "equal":
            continue
        changes.append({
            "operation": operation,
            "approved_position": i1 + 1,
            "approved": expected[i1:i2],
            "transcript": observed[j1:j2],
            "approved_context": expected[max(0, i1 - 8):i2 + 8],
        })
    result = {
        "matches_after_normalization": not changes,
        "focus_terms": focus,
        "changes": changes,
    }
    if readings is not None:
        result["approved_readings"] = readings
    return result


def compare_breeze_input(approved, synthesis_text, focus_terms, readings=None):
    events = [
        {"tag": match.group(), "input_position": match.start() + 1}
        for match in BREEZE_EVENT_TAGS.finditer(synthesis_text)
    ]
    spoken_text = BREEZE_EVENT_TAGS.sub("", synthesis_text)
    result = compare_copy(approved, spoken_text, focus_terms, readings)
    result["breeze_events"] = events
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("approved", type=Path, help="核准台词 UTF-8 文本")
    parser.add_argument("transcript", type=Path, help="转写或合成用稿 UTF-8 文本")
    parser.add_argument("--breeze-input", action="store_true", help="检查合成用稿并列出 Breeze 发声标记")
    parser.add_argument("--readings", type=Path, help="本段已确定写法和读法的 JSON 表")
    parser.add_argument("--focus", action="append", default=[], help="优先复听的词，可重复")
    args = parser.parse_args()
    try:
        approved = args.approved.read_text(encoding="utf-8-sig")
        candidate = args.transcript.read_text(encoding="utf-8-sig")
        compare = compare_breeze_input if args.breeze_input else compare_copy
        readings = None
        if args.readings is not None:
            readings = json.loads(args.readings.read_text(encoding="utf-8-sig"))
            if readings is None:
                raise ValueError("读音表需要是 JSON 对象")
        result = compare(approved, candidate, args.focus, readings)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
