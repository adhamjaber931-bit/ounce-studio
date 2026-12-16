#!/usr/bin/env python3
"""Render Ounce | أونصة scene cards (PNG) from a JSON spec. Needs Pillow with raqm.

Each card is one scene: brand background, أونصة watermark (top-left), step counter,
bottom progress bar, and one of these layouts:
  {"type": "hook",     "text": "الذهب = جريمة؟", "gold": "جريمة", "sub": "1933"}
  {"type": "big",      "value": "$10,000", "label": "غرامة"}
  {"type": "question"}
  {"type": "bars",     "a": ["1933", 20.67, "$20.67"], "b": ["1934", 35, "$35"], "badge": "+69%"}
  {"type": "timeline", "from": "1933", "to": "1974", "label": "41 سنة بلا ذهب"}
  {"type": "choice",   "text": "يتكرر اليوم؟", "options": ["نعم", "لا"]}
  {"type": "thumb",    "text": "ممنوع!", "stamp": "1933"}
  {"type": "quote",    "lines": ["سطر أبيض", "السطر الأخير بالذهبي"]}
  {"type": "thumb_num", "value": "72", "text": "سر المصاري", "sub": "..."}
  hook extras: "coin": "$" (coin label), "slash": false (no red line)
Common keys: "file", "step" (e.g. 3), "steps" (8), "size" ([1080,1920]).

Usage: make_cards.py cards.json -o out_dir
"""
import argparse
import json
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

BG, GOLD, GOLD_L, WHITE, RED, GREY = "#0B0B0C", "#D4AF37", "#F5D77A", "#F4F1EA", "#C0392B", "#3A3A3D"
FONT_CANDIDATES = [
    os.environ.get("OUNCE_FONT", ""),
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
]


def font(size):
    for p in FONT_CANDIDATES:
        if p and os.path.isfile(p):
            return ImageFont.truetype(p, size, layout_engine=ImageFont.Layout.RAQM)
    raise SystemExit("no Arabic-capable font found; set OUNCE_FONT=/path/to/font.ttf")


def text(d, xy, s, size, fill=WHITE, anchor="mm"):
    d.text(xy, s, font=font(size), fill=fill, anchor=anchor, direction="rtl" if any("؀" <= c <= "ۿ" for c in s) else None)


def fit(d, s, max_w, start):
    size = start
    while size > 30 and d.textlength(s, font=font(size)) > max_w:
        size -= 6
    return size


def base(w, h):
    img = Image.new("RGB", (w, h), BG)
    glow = Image.new("RGB", (w, h), BG)
    g = ImageDraw.Draw(glow)
    g.ellipse([w * 0.1, h * 0.25, w * 0.9, h * 0.65], fill="#2A2210")
    return Image.blend(img, glow.filter(ImageFilter.GaussianBlur(w // 5)), 1.0)


def chrome(img, d, w, h, step, steps):
    text(d, (w * 0.06, h * 0.075), "أونصة", int(w * 0.045), GOLD, "lm")
    if step:
        text(d, (w * 0.94, h * 0.075), f"{step:02d}/{steps:02d}", int(w * 0.035), GREY, "rm")
        y, x0, x1 = h * 0.81, w * 0.08, w * 0.92
        seg = (x1 - x0) / steps
        for i in range(steps):
            # RTL progress: first block on the right
            a = x1 - (i + 1) * seg + 4
            d.rounded_rectangle([a, y, a + seg - 8, y + 10], 5, fill=GOLD if i < step else GREY)


def coin(d, cx, cy, r, label="$20"):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill="#A8841E", outline=GOLD_L, width=max(4, r // 18))
    d.ellipse([cx - r * 0.8, cy - r * 0.8, cx + r * 0.8, cy + r * 0.8], outline=GOLD_L, width=max(2, r // 30))
    text(d, (cx, cy), label, int(r * 0.55), "#5A4410")


def render(c, out):
    w, h = c.get("size", [1080, 1920])
    img = base(w, h)
    d = ImageDraw.Draw(img)
    t = c["type"]
    if t == "hook":
        coin(d, w * 0.5, h * 0.33, int(w * 0.2), c.get("coin", "$20"))
        if c.get("slash", True):
            d.line([w * 0.22, h * 0.43, w * 0.78, h * 0.23], fill=RED, width=22)
        s = c["text"]
        size = fit(d, s, w * 0.86, int(w * 0.13))
        text(d, (w / 2, h * 0.56), s, size, WHITE)
        if c.get("gold"):
            gs = font(size)
            bw = d.textlength(c["gold"], font=gs) + 40
            d.rounded_rectangle([w / 2 - bw / 2, h * 0.62, w / 2 + bw / 2, h * 0.62 + size * 1.25], 18, outline=GOLD, width=8)
            text(d, (w / 2, h * 0.62 + size * 0.62), c["gold"], size, GOLD)
        if c.get("sub"):
            text(d, (w / 2, h * 0.74), c["sub"], int(w * 0.07), GOLD_L)
    elif t == "big":
        text(d, (w / 2, h * 0.42), c["value"], fit(d, c["value"], w * 0.86, int(w * 0.2)), GOLD)
        text(d, (w / 2, h * 0.55), c.get("label", ""), int(w * 0.08), WHITE)
    elif t == "question":
        text(d, (w / 2, h * 0.45), "؟", int(w * 0.6), GOLD)
    elif t == "bars":
        (la, va, ta), (lb, vb, tb) = c["a"], c["b"]
        base_y, top = h * 0.70, h * 0.26
        scale = (base_y - top) / max(va, vb)
        for (lab, v, tag), x in [((la, va, ta), w * 0.30), ((lb, vb, tb), w * 0.70)]:
            y = base_y - v * scale
            d.rounded_rectangle([x - w * 0.12, y, x + w * 0.12, base_y], 16, fill=GOLD if v == max(va, vb) else "#8A7124")
            text(d, (x, y - w * 0.06), tag, int(w * 0.08), WHITE)
            text(d, (x, base_y + w * 0.06), lab, int(w * 0.06), GREY)
        if c.get("badge"):
            text(d, (w / 2, h * 0.17), c["badge"], int(w * 0.13), GOLD_L)
    elif t == "timeline":
        y = h * 0.45
        d.line([w * 0.12, y, w * 0.88, y], fill=GOLD, width=14)
        for x, lab in [(w * 0.88, c["from"]), (w * 0.12, c["to"])]:  # RTL: start on the right
            d.ellipse([x - 30, y - 30, x + 30, y + 30], fill=GOLD_L)
            text(d, (x, y + 90), lab, int(w * 0.08), WHITE)
        text(d, (w / 2, y - 140), c.get("label", ""), fit(d, c.get("label", ""), w * 0.86, int(w * 0.09)), GOLD)
    elif t == "choice":
        text(d, (w / 2, h * 0.35), c["text"], fit(d, c["text"], w * 0.86, int(w * 0.11)), WHITE)
        for i, o in enumerate(c["options"]):
            x = w * (0.70 - 0.40 * i)
            d.rounded_rectangle([x - w * 0.16, h * 0.47, x + w * 0.16, h * 0.56], 30, outline=GOLD, width=8)
            text(d, (x, h * 0.515), o, int(w * 0.08), GOLD)
    elif t == "thumb":
        coin(d, w * 0.5, h * 0.40, int(w * 0.3))
        for i in range(6):
            x = w * (0.15 + i * 0.14)
            d.rectangle([x, h * 0.12, x + w * 0.035, h * 0.68], fill="#141416")
        d.rounded_rectangle([w * 0.55, h * 0.55, w * 0.92, h * 0.63], 12, outline=RED, width=10)
        text(d, (w * 0.735, h * 0.59), c.get("stamp", ""), int(w * 0.08), RED)
        text(d, (w / 2, h * 0.76), c["text"], fit(d, c["text"], w * 0.9, int(w * 0.2)), GOLD_L)
    elif t == "quote":
        lines = c["lines"]
        for n, s in enumerate(lines):
            col = GOLD if n == len(lines) - 1 else WHITE
            text(d, (w / 2, h * (0.40 + 0.11 * n)), s, fit(d, s, w * 0.86, int(w * 0.09)), col)
        d.line([w * 0.35, h * 0.33, w * 0.65, h * 0.33], fill=GOLD, width=6)
    elif t == "thumb_num":
        coin(d, w * 0.5, h * 0.36, int(w * 0.34), "")
        text(d, (w / 2, h * 0.36), c["value"], int(w * 0.36), "#3B2C08")
        text(d, (w / 2, h * 0.66), c["text"], fit(d, c["text"], w * 0.9, int(w * 0.16)), GOLD_L)
        if c.get("sub"):
            text(d, (w / 2, h * 0.75), c["sub"], int(w * 0.07), WHITE)
    else:
        raise SystemExit(f"unknown card type: {t}")
    chrome(img, d, w, h, c.get("step"), c.get("steps", 8))
    img.save(out, optimize=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("-o", "--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    with open(a.spec, encoding="utf-8") as f:
        cards = json.load(f)
    for c in cards:
        p = os.path.join(a.out, c["file"])
        render(c, p)
        print("ok", p)


if __name__ == "__main__":
    main()
