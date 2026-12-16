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


def snap_to_pauses(spans, pauses, total, weights=None, no_pause_cost=0.6, unused_cost=1.5):
    """Align caption boundaries to real pauses with a global, order-preserving match.

    Dynamic programming over (pause i, boundary k): each boundary either takes the
    next pause (cost = distance to its estimate) or takes none (fixed cost, e.g. a
    mid-sentence split). Unused pauses cost unused_cost * their length, so long
    pauses are rarely skipped. Unmatched boundaries are interpolated by weight.
    """
    K = len(spans) - 1
    if not pauses or K <= 0:
        return spans
    est = [s[1] for s in spans[:-1]]
    mids = [(a + b) / 2 for a, b in pauses]
    P = len(pauses)
    INF = float("inf")
    dp = [[INF] * (K + 1) for _ in range(P + 1)]
    bk = [[None] * (K + 1) for _ in range(P + 1)]
    dp[0][0] = 0.0
    for i in range(P + 1):
        for k in range(K + 1):
            c = dp[i][k]
            if c == INF:
                continue
            if i < P:  # skip pause i
                v = c + unused_cost * (pauses[i][1] - pauses[i][0])
                if v < dp[i + 1][k]:
                    dp[i + 1][k], bk[i + 1][k] = v, (i, k, None)
            if k < K:  # boundary k without a pause
                v = c + no_pause_cost
                if v < dp[i][k + 1]:
                    dp[i][k + 1], bk[i][k + 1] = v, (i, k, None)
            if i < P and k < K:  # boundary k at pause i
                v = c + abs(mids[i] - est[k])
                if v < dp[i + 1][k + 1]:
                    dp[i + 1][k + 1], bk[i + 1][k + 1] = v, (i, k, i)
    match = [None] * K
    i, k = P, K
    while (i, k) != (0, 0):
        pi, pk, used = bk[i][k]
        if used is not None:
            match[pk] = used
        i, k = pi, pk
    # boundary times: (end of caption k, start of caption k+1)
    bounds = [(pauses[m][0], pauses[m][1]) if m is not None else None for m in match]
    w = weights or [1.0] * len(spans)
    k = 0
    while k < K:
        if bounds[k] is not None:
            k += 1
            continue
        j = k
        while j < K and bounds[j] is None:
            j += 1
        left = bounds[k - 1][1] if k > 0 else 0.0
        right = bounds[j][0] if j < K else total
        seg = w[k:j + 1]
        acc = left
        for n in range(k, j):
            acc += (right - left) * w[n] / sum(seg)
            bounds[n] = (acc, acc)
        k = j
    out = []
    prev = 0.0
    for n in range(len(spans)):
        end = bounds[n][0] if n < K else total
        out.append([prev, max(end, prev + 0.3)])
        prev = bounds[n][1] if n < K else total
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("voiceover")
    ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--wps", type=float, default=2.2, help="words per second (default 2.2)")
    ap.add_argument("--total", type=float, help="measured audio length in seconds; rescales timing")
    ap.add_argument("--gap", type=float, default=0.3, help="pause between voiceover lines (s)")
    ap.add_argument("--audio", help="recorded voiceover (mp3/wav): sets --total from it and snaps caption breaks to real pauses (needs ffmpeg)")
    ap.add_argument("--noise", default="-35dB", help="silence threshold for --audio")
    ap.add_argument("--min-pause", type=float, default=0.12, help="shortest pause (s) for --audio")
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

    # duration estimate: characters (Arabic word length varies a lot), converted to word-seconds
    def spoken_len(s):
        # digits and % are written short but spoken long ("72" = "اثنين وسبعين")
        s = re.sub(r"[^\w%]", "", s)
        return len(re.sub(r"[\d%]", "", s)) + 5 * len(re.findall(r"\d", s)) + 5 * s.count("%")

    chars = [spoken_len("".join(p)) for p, _ in caps]
    cpw = sum(chars) / max(1, sum(len(p) for p, _ in caps))
    durs = [max(a.min_dur, c / cpw / a.wps) for c in chars]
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
        spans = snap_to_pauses(spans, detect_pauses(a.audio, a.noise, a.min_pause), a.total, weights=chars)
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
