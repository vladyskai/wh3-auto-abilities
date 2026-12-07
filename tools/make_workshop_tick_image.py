#!/usr/bin/env python3
"""Combine the MCT screenshot and the battle screenshot (round 223, the tick and cross badges) into one Workshop image:
a circle on the checkbox and an arrow to the changed badges.
Usage: make_workshop_tick_image.py <mct.png> <battle.png> <out.png>"""
import math
import sys

from PIL import Image, ImageDraw, ImageFont

GOLD = (255, 200, 60)
BG = (14, 12, 12)
SCALE = 1.5
PX, PY = 780, 393          # where the battle screenshot goes
CHECK = (1295, 316)        # the checkbox in the MCT screenshot
BADGES = (108, 66, 256, 150)   # the two badges in the battle screenshot (left, top, right, bottom)


def font(size):
    for name in ("georgiab.ttf", "georgia.ttf", "arialbd.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def arrow(d, a, b, width=6, head=26):
    d.line([a, b], fill=GOLD, width=width)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    pts = [b]
    for off in (2.6, -2.6):
        pts.append((b[0] + head * math.cos(ang + off), b[1] + head * math.sin(ang + off)))
    d.polygon(pts, fill=GOLD)


def main():
    mct = Image.open(sys.argv[1]).convert("RGB")
    bat = Image.open(sys.argv[2]).convert("RGB")
    bat = bat.resize((int(bat.width * SCALE), int(bat.height * SCALE)), Image.LANCZOS)
    w, h = mct.width, PY + bat.height + 20
    img = Image.new("RGB", (w, h), BG)
    img.paste(mct, (0, 0))
    img.paste(bat, (PX, PY))
    d = ImageDraw.Draw(img)
    r = 34
    d.ellipse([CHECK[0] - r, CHECK[1] - r, CHECK[0] + r, CHECK[1] + r], outline=GOLD, width=6)
    l, t, rr, b = [v * SCALE for v in BADGES]
    box = [PX + l, PY + t, PX + rr, PY + b]
    d.ellipse(box, outline=GOLD, width=6)
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    start = (CHECK[0], CHECK[1] + r + 4)
    ang = math.atan2(start[1] - cy, start[0] - cx)
    end = (cx + (box[2] - box[0]) / 2 * math.cos(ang) + 10, cy + (box[3] - box[1]) / 2 * math.sin(ang) - 10)
    arrow(d, start, end)
    f1, f2 = font(40), font(28)
    x, y = 40, PY + 110
    d.text((x, y), "New, optional:", font=f1, fill=GOLD)
    d.text((x, y + 70), "tick and cross badges", font=f1, fill=(240, 240, 240))
    lines = ["Green tick = the mod casts it (was A)", "Red cross = you cast it yourself (was M)",
             "", "Needs the Mod Configuration Tool.", "Without it you keep the letters A and M."]
    for i, line in enumerate(lines):
        d.text((x, y + 160 + i * 42), line, font=f2, fill=(210, 210, 210))
    img.save(sys.argv[3])
    print("wrote", sys.argv[3], img.size)


if __name__ == "__main__":
    main()
