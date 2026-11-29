#!/usr/bin/env python3
"""Review approved copy against a transcript or a prepared Breeze input."""

import argparse
import difflib
import json
from pathlib import Path
import re
import unicodedata


PAUSE_MARKS = re.compile(r"[\s,、。.!?;:…“”‘’「」『』《》()]+")
BREEZE_EVENT_TAGS = re.compile(r"\[(?:笑|咳嗽|清嗓子|叹气)\]")


def strip_pause(match):
    start, end = match.span()
    text = match.string
    if 0 < start and end < len(text):
        left, right = text[start - 1], text[end]
        if all(char.isascii() and char.isalnum() for char in (left, right)):
            # Keep decimals, separators and boundaries inside numbers or names.
            return match.group().strip() or " "
    return ""


def normalize_copy(text):
    return PAUSE_MARKS.sub(strip_pause, unicodedata.normalize("NFKC", text))


def compare_copy(approved, transcript, focus_terms):
    expected = normalize_copy(approved)
    observed = normalize_copy(transcript)
    if not expected:
        raise ValueError("核准台词为空。")

    focus = []
    for term in focus_terms:
        key = normalize_copy(term)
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
    return {
        "matches_after_normalization": not changes,
        "focus_terms": focus,
        "changes": changes,
    }


def compare_breeze_input(approved, synthesis_text, focus_terms):
    events = [
        {"tag": match.group(), "input_position": match.start() + 1}
        for match in BREEZE_EVENT_TAGS.finditer(synthesis_text)
    ]
    spoken_text = BREEZE_EVENT_TAGS.sub("", synthesis_text)
    result = compare_copy(approved, spoken_text, focus_terms)
    result["breeze_events"] = events
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("approved", type=Path, help="核准台词 UTF-8 文本")
    parser.add_argument("transcript", type=Path, help="转写或合成用稿 UTF-8 文本")
    parser.add_argument("--breeze-input", action="store_true", help="检查合成用稿并列出 Breeze 发声标记")
    parser.add_argument("--focus", action="append", default=[], help="优先复听的词，可重复")
    args = parser.parse_args()
    try:
        approved = args.approved.read_text(encoding="utf-8-sig")
        candidate = args.transcript.read_text(encoding="utf-8-sig")
        compare = compare_breeze_input if args.breeze_input else compare_copy
        result = compare(approved, candidate, args.focus)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
