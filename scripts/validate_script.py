#!/usr/bin/env python3
"""Validate script_spoken.txt for kid-friendly simplicity, conciseness, and AI TTS readiness."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

FILLER_PHRASES = [
    "hey guys",
    "welcome back",
    "in today's video",
    "in this video",
    "let's dive in",
    "before we begin",
    "without further ado",
    "don't forget to subscribe",
    "smash that like button",
]

DISALLOWED_CHARS_RE = re.compile(r"[—–/\(\)\[\]\*#_<>~`|]")
DIGIT_RE = re.compile(r"\d")
CURRENCY_PCT_RE = re.compile(r"[$€£¥%]")


def estimate_syllables(word: str) -> int:
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return 0
    w = re.sub(r"(?:es|ed|e)$", "", w) or w
    groups = re.findall(r"[aeiouy]+", w)
    return max(1, len(groups))


def validate_spoken_text(text: str, wps: float = 2.4) -> dict:
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    errors: list[str] = []
    warnings: list[str] = []
    total_words = 0

    for idx, line in enumerate(lines, start=1):
        low = line.lower()
        for filler in FILLER_PHRASES:
            if filler in low:
                errors.append(f"Line {idx}: filler phrase '{filler}' found — cut it.")

        if DIGIT_RE.search(line):
            errors.append(f"Line {idx}: contains digits ('{line}') — spell out numbers/years for TTS.")

        if CURRENCY_PCT_RE.search(line):
            errors.append(f"Line {idx}: contains symbol ($/%/etc.) — write 'dollars' or 'percent'.")

        if DISALLOWED_CHARS_RE.search(line):
            errors.append(f"Line {idx}: contains disallowed punctuation/markup (em-dash, brackets, slash, #).")

        words = line.split()
        total_words += len(words)
        if len(words) > 22:
            errors.append(f"Line {idx}: {len(words)} words (>22) — split into shorter spoken beats.")
        elif len(words) > 16:
            warnings.append(f"Line {idx}: {len(words)} words (aim for 6-14 words for simple clarity).")

        hard_words = [
            re.sub(r"[^a-zA-Z-]", "", w)
            for w in words
            if estimate_syllables(w) >= 4 and len(w) > 10
        ]
        if len(hard_words) >= 2:
            warnings.append(
                f"Line {idx}: multiple complex words ({', '.join(hard_words)}) — simplify if possible for 10-year-old clarity."
            )

    est_sec = round(total_words / wps, 1) if total_words else 0.0
    return {
        "ok": len(errors) == 0,
        "lines": len(lines),
        "words": total_words,
        "estimated_seconds": est_sec,
        "errors": errors,
        "warnings": warnings,
    }


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: validate_script.py <script_spoken.txt> [--json]", file=sys.stderr)
        return 2

    path = Path(sys.argv[1])
    as_json = "--json" in sys.argv
    if not path.is_file():
        print(f"File not found: {path}", file=sys.stderr)
        return 2

    result = validate_spoken_text(path.read_text(encoding="utf-8-sig"))
    if as_json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Lines: {result['lines']} | Words: {result['words']} | Est runtime: {result['estimated_seconds']}s")
        for err in result["errors"]:
            print(f"  ERROR: {err}")
        for warn in result["warnings"]:
            print(f"  WARN : {warn}")
        print("RESULT:", "PASS" if result["ok"] else "FAIL")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
