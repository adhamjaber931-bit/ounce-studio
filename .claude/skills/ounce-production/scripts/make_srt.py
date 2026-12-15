#!/usr/bin/env python3
"""Build an SRT subtitle file from an Arabic voiceover text (stdlib only).

Each non-empty line of the voiceover is one block. Lines starting with '#' are
performance notes and are skipped. Text inside [brackets] is removed.
Timing is estimated from word count (--wps words per second, default 2.2 ~ 130 wpm),
or stretched to a measured recording length with --total SECONDS.
Long lines are split into captions of at most --max-words words.

Usage:
  make_srt.py 05-voiceover.txt -o 07-subtitles.srt [--wps 2.2] [--total 47.5] [--gap 0.3]
"""
import argparse
import re
import sys


def fmt(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def chunk(words, max_words):
    """Split into near-equal chunks, preferring breaks after punctuation."""
    # 1) split into clauses at punctuation (keeps numbers like "ستة آلاف" together)
    clauses, cur = [], []
    for w in words:
        cur.append(w)
        if re.search(r"[،,.؟?!:؛…]$", w):
            clauses.append(cur)
            cur = []
    if cur:
        clauses.append(cur)
    # 2) merge short neighbouring clauses, 3) split long clauses into balanced parts
    out = []
    for c in clauses:
        if (out and len(out[-1]) + len(c) <= max_words and len(c) <= 2
                and not re.search(r"[.؟?!]$", out[-1][-1])):
            out[-1] = out[-1] + c
        elif len(c) <= max_words:
            out.append(c)
        else:
            n = -(-len(c) // max_words)
            size = -(-len(c) // n)
            out.extend(c[i:i + size] for i in range(0, len(c), size))
    return out


def detect_pauses(audio, noise="-35dB", min_len=0.12):
    """Return [(start, end)] of pauses in the recording, using ffmpeg silencedetect."""
    import subprocess
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", audio, "-af",
                        f"silencedetect=noise={noise}:d={min_len}", "-f", "null", "-"],
                       capture_output=True, text=True)
    starts = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", r.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", r.stderr)]
    return list(zip(starts, ends))


def snap_to_pauses(spans, pauses, total, window=1.5):
    """Move each boundary between captions to the nearest unused pause (in order)."""
    if not pauses:
        return spans
    j = 0
    for k in range(len(spans) - 1):
        b = spans[k][1]
        best = None
        for i in range(j, len(pauses)):
            mid = (pauses[i][0] + pauses[i][1]) / 2
            if mid - b > window:
                break
            if abs(mid - b) <= window and (best is None or abs(mid - b) < abs(sum(pauses[best]) / 2 - b)):
                best = i
        if best is not None:
            spans[k][1] = pauses[best][0]
            spans[k + 1][0] = pauses[best][1]
            j = best + 1
    spans[0][0] = 0.0
    spans[-1][1] = min(spans[-1][1], total) if spans[-1][1] > spans[-1][0] else total
    for s in spans:  # never let a caption collapse
        if s[1] - s[0] < 0.3:
            s[1] = s[0] + 0.3
    return spans


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("voiceover")
    ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--wps", type=float, default=2.2, help="words per second (default 2.2)")
    ap.add_argument("--total", type=float, help="measured audio length in seconds; rescales timing")
    ap.add_argument("--gap", type=float, default=0.3, help="pause between voiceover lines (s)")
    ap.add_argument("--audio", help="recorded voiceover (mp3/wav): sets --total from it and snaps caption breaks to real pauses (needs ffmpeg)")
    ap.add_argument("--max-words", type=int, default=7)
    ap.add_argument("--min-dur", type=float, default=0.8)
    a = ap.parse_args()
    if a.audio and not a.total:
        import subprocess
        a.total = float(subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.audio],
            capture_output=True, text=True, check=True).stdout.strip())

    lines = []
    with open(a.voiceover, encoding="utf-8") as f:
        for raw in f:
            s = re.sub(r"\[[^\]]*\]", "", raw).strip()
            if not s or s.startswith("#"):
                continue
            lines.append(s.split())
    if not lines:
        sys.exit("error: voiceover has no spoken lines")

    caps = []  # (words, is_last_of_line)
    for words in lines:
        parts = chunk(words, a.max_words)
        for i, p in enumerate(parts):
            caps.append((p, i == len(parts) - 1))

    durs = [max(a.min_dur, len(p) / a.wps) for p, _ in caps]
    gaps = [a.gap if last else 0.0 for _, last in caps]
    gaps[-1] = 0.0
    est = sum(durs) + sum(gaps)
    scale = (a.total / est) if a.total else 1.0

    spans = []
    t = 0.0
    for d, g in zip(durs, gaps):
        spans.append([t, t + d * scale])
        t = spans[-1][1] + g * scale
    if a.audio:
        spans = snap_to_pauses(spans, detect_pauses(a.audio), t)
        t = spans[-1][1]
    out = []
    for i, ((p, _), (start, end)) in enumerate(zip(caps, spans), 1):
        out.append(f"{i}\n{fmt(start)} --> {fmt(end)}\n{' '.join(p)}\n")
    with open(a.out, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    words = sum(len(l) for l in lines)
    mode = f"scaled to {a.total:.1f}s" if a.total else f"estimated at {a.wps} w/s"
    print(f"ok: {len(caps)} captions, {words} words, {t:.1f}s ({mode}) -> {a.out}")


if __name__ == "__main__":
    main()
