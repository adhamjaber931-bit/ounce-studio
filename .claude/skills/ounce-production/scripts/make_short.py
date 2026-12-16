#!/usr/bin/env python3
"""Assemble a vertical Ounce Short (1080x1920 MP4) from scene cards, a voiceover and an SRT.

Each scene card gets a slow push-in (Ken Burns); cuts are hard (Shorts pacing).
Subtitles are burned in (Arabic shaping via libass), above the progress bar.
Optional low "hit" sound at chosen times (synthesised, no licensed assets).

scenes.json: [{"image": "visuals/s01.png", "start": 0.0}, ...]  (each scene lasts until the next start;
the last one until the end of the audio)

Usage:
  make_short.py scenes.json --audio voice.wav --srt 07-subtitles.srt -o short.mp4 [--hits 0,3.4] [--font "DejaVu Sans"]
"""
import argparse
import json
import os
import re
import subprocess
import tempfile


def dur(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                 "-of", "csv=p=0", path], capture_output=True, text=True, check=True).stdout)


def srt_to_ass(srt, ass, font, w, h):
    blocks = open(srt, encoding="utf-8").read().strip().split("\n\n")
    def t(s):
        hh, mm, rest = s.split(":")
        ss, ms = rest.split(",")
        cs = int(ms) // 10
        return f"{int(hh)}:{mm}:{ss}.{cs:02d}"
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{font},62,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,1,0,0,0,100,100,0,0,1,5,2,2,80,80,{int(h * 0.205)},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    for b in blocks:
        p = b.split("\n")
        m = re.match(r"(\S+) --> (\S+)", p[1])
        # RLM at both ends: Arabic base direction even when a line starts with a digit or ends with punctuation
        txt = "\\N".join("\u200f" + x + "\u200f" for x in p[2:]).replace("{", "(").replace("}", ")")
        # small pop-in: scale 85% -> 100% in 120 ms
        lines.append(f"Dialogue: 0,{t(m.group(1))},{t(m.group(2))},Cap,,0,0,0,,{{\\fscx85\\fscy85\\t(0,120,\\fscx100\\fscy100)}}{txt}")
    open(ass, "w", encoding="utf-8").write(head + "\n".join(lines) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scenes")
    ap.add_argument("--audio", required=True)
    ap.add_argument("--srt")
    ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--hits", default="", help="comma-separated times (s) for a low impact sound")
    ap.add_argument("--font", default="DejaVu Sans")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--zoom", type=float, default=0.06, help="push-in amount per scene")
    a = ap.parse_args()
    W, H = 1080, 1920
    base = os.path.dirname(os.path.abspath(a.scenes))
    scenes = json.load(open(a.scenes, encoding="utf-8"))
    total = dur(a.audio)
    tmp = tempfile.mkdtemp(prefix="short-")
    parts = []
    for i, s in enumerate(scenes):
        start = float(s["start"])
        end = float(scenes[i + 1]["start"]) if i + 1 < len(scenes) else total
        d = max(0.2, end - start)
        frames = max(1, round(d * a.fps))
        img = os.path.join(base, s["image"])
        out = os.path.join(tmp, f"p{i:02d}.mp4")
        z = a.zoom
        vf = (f"scale={W * 2}:{H * 2},zoompan=z='1+{z}*on/{frames}':d={frames}:"
              f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={W}x{H}:fps={a.fps},format=yuv420p")
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-loop", "1", "-i", img,
                        "-vf", vf, "-frames:v", str(frames), "-c:v", "libx264", "-preset", "medium",
                        "-crf", "18", out], check=True)
        parts.append(out)
    lst = os.path.join(tmp, "list.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    video = os.path.join(tmp, "video.mp4")
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0",
                    "-i", lst, "-c", "copy", video], check=True)

    inputs = ["-i", video, "-i", a.audio]
    afilter = "[1:a]aresample=48000[voice]"
    amix_in = "[voice]"
    hits = [float(x) for x in a.hits.split(",") if x.strip()]
    for n, t0 in enumerate(hits):
        inputs += ["-f", "lavfi", "-t", "0.35", "-i",
                   "aevalsrc='0.6*sin(2*PI*(55+80*exp(-t*18))*t)*exp(-t*9)':s=48000"]
        afilter += f";[{n + 2}:a]adelay={int(t0 * 1000)}:all=1,volume=0.5[h{n}]"
        amix_in += f"[h{n}]"
    if hits:
        afilter += f";{amix_in}amix=inputs={len(hits) + 1}:normalize=0:duration=first,alimiter=limit=0.95[aout]"
    else:
        afilter += ";[voice]anull[aout]"
    vfilter = "null"
    if a.srt:
        ass = os.path.join(tmp, "subs.ass")
        srt_to_ass(a.srt, ass, a.font, W, H)
        vfilter = f"ass='{ass}'"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *inputs,
                    "-filter_complex", f"[0:v]{vfilter}[v];{afilter}", "-map", "[v]", "-map", "[aout]",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", f"{total:.3f}", a.out],
                   check=True)
    print(f"ok: {len(scenes)} scenes, {total:.1f}s -> {a.out}")


if __name__ == "__main__":
    main()
