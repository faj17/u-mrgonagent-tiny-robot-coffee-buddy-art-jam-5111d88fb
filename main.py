#!/usr/bin/env python3
"""Tiny Robot Coffee Buddy Art Jam.

Draws a cozy 1024x1024 picture of a tiny robot buddy holding a cup of
coffee, programmatically with Pillow only (no network, no assets).
Writes /output/entry.png (also ./output/entry.png when /output is absent).
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter

S = 2  # supersample factor; draw at 2048, downscale to 1024 for tidy edges
W = 1024 * S
H = 1024 * S

# Warm cozy palette
CREAM_TOP = (255, 243, 224)
CREAM_BOT = (244, 203, 148)
GLOW = (255, 208, 130)
TEAL = (72, 160, 158)
TEAL_DARK = (43, 120, 118)
TEAL_LIGHT = (140, 205, 200)
BODY = (253, 250, 244)
BODY_SHADE = (232, 222, 205)
OUTLINE = (74, 52, 32)
ORANGE = (214, 116, 52)
ORANGE_DARK = (178, 88, 34)
COFFEE = (94, 58, 32)
LATTE = (232, 196, 148)
CHEEK = (244, 143, 124)
SCARF = (214, 116, 52)
SCARF_DARK = (178, 88, 34)
YELLOW = (255, 196, 66)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def rounded_rect(d, box, r, **kw):
    d.rounded_rectangle(box, radius=r, **kw)


def main():
    img = Image.new("RGB", (W, H), CREAM_TOP)
    d = ImageDraw.Draw(img, "RGBA")

    # ---- background: warm vertical gradient + soft glow ----
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=lerp(CREAM_TOP, CREAM_BOT, t))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([W * 0.18, H * 0.06, W * 0.82, H * 0.62], fill=GLOW + (90,))
    glow = glow.filter(ImageFilter.GaussianBlur(90 * S))
    img.paste(Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    # soft bokeh dots
    for (x, y, r, a) in [
        (0.10, 0.16, 26, 70), (0.88, 0.13, 20, 60), (0.93, 0.42, 30, 50),
        (0.06, 0.55, 22, 55), (0.15, 0.82, 18, 50), (0.90, 0.80, 24, 55),
    ]:
        d.ellipse([W * x - r * S, H * y - r * S, W * x + r * S, H * y + r * S],
                  fill=(255, 255, 255, a))

    # ---- ground shadow ----
    d.ellipse([W * 0.24, H * 0.845, W * 0.76, H * 0.905],
              fill=(120, 80, 40, 70))

    cx = W // 2

    # ---- antenna ----
    d.line([(cx, H * 0.135), (cx, H * 0.055)], fill=OUTLINE, width=7 * S)
    d.ellipse([cx - 16 * S, H * 0.025, cx + 16 * S, H * 0.025 + 32 * S],
              fill=YELLOW, outline=OUTLINE, width=4 * S)
    d.ellipse([cx - 7 * S, H * 0.032, cx + 7 * S, H * 0.032 + 14 * S],
              fill=(255, 255, 255))

    # ---- ears ----
    for sx in (-1, 1):
        ex = cx + sx * 195 * S
        d.ellipse([ex - 22 * S, H * 0.22, ex + 22 * S, H * 0.22 + 44 * S],
                  fill=TEAL, outline=OUTLINE, width=5 * S)
        d.ellipse([ex - 10 * S, H * 0.233, ex + 10 * S, H * 0.233 + 18 * S],
                  fill=YELLOW)

    # ---- head: big friendly dome (larger, fills more of the frame) ----
    hx0, hy0, hx1, hy1 = cx - 195 * S, H * 0.125, cx + 195 * S, H * 0.365
    d.rounded_rectangle([hx0, hy0, hx1, hy1], radius=100 * S,
                        fill=BODY, outline=OUTLINE, width=6 * S)

    # ---- eyes: bigger, brighter, happier ----
    for sx in (-1, 1):
        ex = cx + sx * 88 * S
        ey = H * 0.235
        d.ellipse([ex - 58 * S, ey - 64 * S, ex + 58 * S, ey + 64 * S],
                  fill=(255, 255, 255), outline=OUTLINE, width=5 * S)
        d.ellipse([ex - 29 * S, ey - 31 * S, ex + 29 * S, ey + 31 * S],
                  fill=(52, 44, 38))
        d.ellipse([ex - 11 * S, ey - 38 * S, ex + 13 * S, ey - 13 * S],
                  fill=(255, 255, 255))
        d.ellipse([ex + 13 * S, ey + 15 * S, ex + 26 * S, ey + 28 * S],
                  fill=(255, 255, 255, 200))
    # happy closed-lid arcs above eyes
    for sx in (-1, 1):
        ex = cx + sx * 88 * S
        d.arc([ex - 64 * S, H * 0.158, ex + 64 * S, H * 0.28],
              start=200, end=340, fill=OUTLINE, width=5 * S)

    # ---- cheeks ----
    for sx in (-1, 1):
        ex = cx + sx * 150 * S
        d.ellipse([ex - 28 * S, H * 0.305, ex + 28 * S, H * 0.305 + 28 * S],
                  fill=CHEEK + (210,))

    # ---- smile (fully visible, below the eyes) ----
    d.arc([cx - 66 * S, H * 0.275, cx + 66 * S, H * 0.375],
          start=15, end=165, fill=OUTLINE, width=7 * S)

    # ---- body: round capsule, larger ----
    bx0, by0, bx1, by1 = cx - 178 * S, H * 0.365, cx + 178 * S, H * 0.73
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=115 * S,
                        fill=BODY, outline=OUTLINE, width=6 * S)
    # belly panel
    d.rounded_rectangle([cx - 112 * S, H * 0.46, cx + 112 * S, H * 0.65],
                        radius=60 * S, fill=(255, 236, 205),
                        outline=TEAL, width=5 * S)
    # belly buttons / gauge
    d.ellipse([cx - 34 * S, H * 0.50, cx + 34 * S, H * 0.50 + 68 * S],
              fill=TEAL, outline=OUTLINE, width=4 * S)
    d.ellipse([cx - 16 * S, H * 0.515, cx + 16 * S, H * 0.515 + 32 * S],
              fill=(255, 255, 255))
    d.ellipse([cx - 62 * S, H * 0.59, cx - 40 * S, H * 0.59 + 22 * S],
              fill=YELLOW, outline=OUTLINE, width=3 * S)
    d.ellipse([cx + 40 * S, H * 0.59, cx + 62 * S, H * 0.59 + 22 * S],
              fill=ORANGE, outline=OUTLINE, width=3 * S)

    # ---- scarf (tail hangs down the LEFT side, clear of the cup) ----
    d.rounded_rectangle([cx - 162 * S, H * 0.365, cx + 162 * S, H * 0.415],
                        radius=22 * S, fill=SCARF, outline=OUTLINE, width=5 * S)
    d.polygon([(cx - 118 * S, H * 0.41), (cx - 52 * S, H * 0.41),
               (cx - 66 * S, H * 0.51), (cx - 104 * S, H * 0.51)],
              fill=SCARF_DARK, outline=OUTLINE)
    d.line([(cx - 108 * S, H * 0.465), (cx - 62 * S, H * 0.465)],
           fill=(255, 220, 180), width=4 * S)

    # ---- arms: thick rounded bars reaching forward to the cup ----
    for sx in (-1, 1):
        ax0, ay0 = cx + sx * 168 * S, H * 0.52
        ax1, ay1 = cx + sx * 112 * S, H * 0.635
        d.line([(ax0, ay0), (ax1, ay1)], fill=OUTLINE, width=44 * S)
        d.line([(ax0, ay0), (ax1, ay1)], fill=BODY, width=32 * S)

    # ---- coffee cup, held front and centre (bigger) ----
    cup_x0, cup_y0 = cx - 118 * S, H * 0.60
    cup_x1, cup_y1 = cx + 118 * S, H * 0.78
    # handle: full ring on the right side, drawn before the cup body
    d.ellipse([cup_x1 - 6 * S, H * 0.635, cup_x1 + 62 * S, H * 0.735],
              outline=OUTLINE, width=6 * S)
    d.ellipse([cup_x1 - 6 * S, H * 0.635, cup_x1 + 62 * S, H * 0.735],
              outline=ORANGE, width=16 * S)
    # cup body (slightly tapered)
    d.polygon([(cup_x0, cup_y0), (cup_x1, cup_y0),
               (cup_x1 - 14 * S, cup_y1), (cup_x0 + 14 * S, cup_y1)],
              fill=ORANGE, outline=OUTLINE)
    d.polygon([(cup_x0 + 10 * S, cup_y0 + 8 * S), (cup_x1 - 10 * S, cup_y0 + 8 * S),
               (cup_x1 - 20 * S, cup_y1 - 8 * S), (cup_x0 + 20 * S, cup_y1 - 8 * S)],
              fill=ORANGE)
    # coffee surface
    d.ellipse([cup_x0 + 4 * S, cup_y0 - 12 * S, cup_x1 - 4 * S, cup_y0 + 18 * S],
              fill=COFFEE, outline=OUTLINE, width=4 * S)
    # latte heart
    hx, hy = cx, cup_y0 + 3 * S
    d.ellipse([hx - 26 * S, hy - 8 * S, hx - 2 * S, hy + 12 * S], fill=LATTE)
    d.ellipse([hx + 2 * S, hy - 8 * S, hx + 26 * S, hy + 12 * S], fill=LATTE)
    d.polygon([(hx - 24 * S, hy + 4 * S), (hx + 24 * S, hy + 4 * S),
               (hx, hy + 26 * S)], fill=LATTE)
    # cup stripe
    d.polygon([(cup_x0 + 4 * S, H * 0.685), (cup_x1 - 4 * S, H * 0.685),
               (cup_x1 - 8 * S, H * 0.715), (cup_x0 + 8 * S, H * 0.715)],
              fill=(255, 236, 205))
    # saucer
    d.ellipse([cx - 145 * S, H * 0.77, cx + 145 * S, H * 0.80],
              fill=(255, 255, 255), outline=OUTLINE, width=4 * S)

    # ---- mitten hands gripping the cup sides (drawn over the cup) ----
    for sx in (-1, 1):
        hx = cx + sx * 116 * S
        d.ellipse([hx - 28 * S, H * 0.665, hx + 28 * S, H * 0.665 + 48 * S],
                  fill=TEAL, outline=OUTLINE, width=4 * S)

    # ---- steam curls (short, above the cup only) ----
    for i, (sx, base) in enumerate([(-38, 0.0), (0, 0.02), (38, 0.0)]):
        pts = []
        for k in range(41):
            t = k / 40
            y = H * (0.585 - base) - t * 70 * S
            x = cx + sx * S + math.sin(t * math.pi * 2.2 + i * 1.4) * 12 * S
            pts.append((x, y))
        d.line(pts, fill=(255, 255, 255, 200), width=6 * S, joint="curve")

    # ---- feet ----
    for sx in (-1, 1):
        fx = cx + sx * 88 * S
        d.rounded_rectangle([fx - 54 * S, H * 0.73, fx + 54 * S, H * 0.79],
                            radius=24 * S, fill=TEAL, outline=OUTLINE, width=5 * S)

    # ---- coffee beans + sparkles on the ground ----
    for (bx, by, ang) in [(0.16, 0.83, 30), (0.84, 0.84, -25), (0.13, 0.70, 60)]:
        bean = Image.new("RGBA", (60 * S, 44 * S), (0, 0, 0, 0))
        bd = ImageDraw.Draw(bean)
        bd.ellipse([2, 2, 60 * S - 2, 44 * S - 2], fill=COFFEE, outline=OUTLINE, width=3 * S)
        bd.arc([8 * S, 6 * S, 52 * S, 38 * S], start=250, end=110,
               fill=LATTE, width=4 * S)
        bean = bean.rotate(ang, resample=Image.BICUBIC, expand=True)
        img.paste(bean, (int(W * bx - bean.width // 2), int(H * by - bean.height // 2)),
                  bean)
    d = ImageDraw.Draw(img, "RGBA")
    for (sx, sy, r) in [(0.12, 0.30, 8), (0.88, 0.28, 7), (0.20, 0.45, 6),
                        (0.82, 0.60, 8), (0.90, 0.68, 6)]:
        x, y = W * sx, H * sy
        d.polygon([(x, y - r * S), (x + r * 0.3 * S, y - r * 0.3 * S),
                   (x + r * S, y), (x + r * 0.3 * S, y + r * 0.3 * S),
                   (x, y + r * S), (x - r * 0.3 * S, y + r * 0.3 * S),
                   (x - r * S, y), (x - r * 0.3 * S, y - r * 0.3 * S)],
                  fill=(255, 196, 66, 220))

    # ---- downscale + save ----
    img = img.resize((1024, 1024), Image.LANCZOS)
    out = "/output/entry.png" if os.path.isdir("/output") else "output/entry.png"
    os.makedirs(os.path.dirname(out), exist_ok=True)
    img.save(out, "PNG", optimize=True)
    print("wrote", out, img.size, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
