#!/usr/bin/env python3
"""Check an Ounce production folder before handing it to Adham (stdlib only).

Checks: required files exist and are non-empty; research claims table rows all
have a confidence mark and an http(s) link; no unverified (⚠️/❌) claim number is
cited by the script; SRT is well-formed and timestamps increase; metadata has
sources + disclaimer + <= 8 hashtags; nothing is marked as published.
Exit code 1 if any error.

Usage: check_production.py productions/2026-12-15-slug
"""
import os
import re
import sys

REQUIRED = ["01-research.md", "02-hooks.md", "03-script.md", "04-scenes.md",
            "05-voiceover.txt", "06-visuals.md", "07-subtitles.srt",
            "08-metadata.md", "09-thumbnail.md", "STATUS.md"]
OK_MARKS = ("✅", "🟡")
BAD_MARKS = ("⚠️", "⚠", "❌")


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def claims(research):
    """Return {num: row_text} for rows of the claims table."""
    rows = {}
    for line in research.splitlines():
        m = re.match(r"^\|\s*(\d+)\s*\|(.*)\|\s*$", line)
        if m:
            rows[int(m.group(1))] = m.group(2)
    return rows


def check(d):
    errs, warns = [], []
    for f in REQUIRED:
        p = os.path.join(d, f)
        if not os.path.isfile(p) or os.path.getsize(p) == 0:
            errs.append(f"missing or empty: {f}")
    if errs:
        return errs, warns

    rows = claims(read(os.path.join(d, "01-research.md")))
    if not rows:
        errs.append("01-research.md: no numbered claims table rows found (| 1 | ... |)")
    weak = set()
    for n, r in rows.items():
        if not any(m in r for m in OK_MARKS + BAD_MARKS):
            errs.append(f"claim #{n}: no confidence mark (✅ 🟡 ⚠️ ❌)")
        if any(m in r for m in BAD_MARKS):
            weak.add(n)
        elif not re.search(r"https?://", r):
            errs.append(f"claim #{n}: usable claim has no http(s) link")

    script = read(os.path.join(d, "03-script.md")) + read(os.path.join(d, "02-hooks.md"))
    cited = {int(x) for x in re.findall(r"#(\d+)", script)}
    for n in sorted(cited & weak):
        errs.append(f"script/hooks cite claim #{n}, which is not verified (⚠️/❌)")
    for n in sorted(cited - set(rows)):
        errs.append(f"script/hooks cite claim #{n}, which is not in the research table")
    if not cited:
        warns.append("script cites no claim numbers (#n) — is every fact traceable?")

    srt = read(os.path.join(d, "07-subtitles.srt")).strip()
    times = re.findall(r"(\d\d):(\d\d):(\d\d),(\d{3}) --> (\d\d):(\d\d):(\d\d),(\d{3})", srt)
    if not times:
        errs.append("07-subtitles.srt: no timestamps")
    prev = -1.0
    for t in times:
        a = int(t[0]) * 3600 + int(t[1]) * 60 + int(t[2]) + int(t[3]) / 1000
        b = int(t[4]) * 3600 + int(t[5]) * 60 + int(t[6]) + int(t[7]) / 1000
        if b <= a or a < prev:
            errs.append(f"07-subtitles.srt: bad timing near {t}")
            break
        prev = b

    meta = read(os.path.join(d, "08-metadata.md"))
    tags = set(re.findall(r"#[\w؀-ۿ_]+", meta))
    if len(tags) > 8:
        warns.append(f"08-metadata.md: {len(tags)} distinct hashtags (channel rule: <= 8)")
    if "http" not in meta:
        errs.append("08-metadata.md: description has no source links")
    if "نصيحة استثمارية" not in meta:
        errs.append("08-metadata.md: missing 'ليس نصيحة استثمارية' disclaimer")

    status = read(os.path.join(d, "STATUS.md"))
    if re.search(r"\[x\].*النشر", status, re.I):
        warns.append("STATUS.md marks publishing approved — confirm Adham said so explicitly")
    return errs, warns


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    errs, warns = check(sys.argv[1])
    for w in warns:
        print("WARN ", w)
    for e in errs:
        print("ERROR", e)
    print("RESULT:", "FAIL" if errs else "PASS", f"({len(errs)} errors, {len(warns)} warnings)")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
