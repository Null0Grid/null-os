#!/usr/bin/env python3
"""Null OS "Whiteout Mode" wallpapers — pure black ink on white, nothing else.
Usage: python3 make_whiteout_wallpapers.py OUTDIR [pattern ...]   (VERTICAL=1 for 2160x3840)
"""
import math, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import make_fun_wallpapers as F
from make_fun_wallpapers import W, H, SS, S, canvas, m, mark, mark_img, SILK

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)


def blank():
    return np.ones((H, W, 3), np.float32)


def ink(acc, img, col=BLACK):
    return F.paint(acc, m(img), col)


def finish(acc, name):
    out = Image.fromarray((np.clip(acc, 0, 1) * 255 + 0.5).astype(np.uint8)).convert("L")
    p = F.OUT / f"{name}{F.SUFFIX}.png"
    out.save(p, optimize=True)
    print("wrote", p)


# ---------- 1. Mono Horizon ----------
def horizon():
    acc = blank()
    hy = int(H * 0.62)
    cx, cy, R = W / 2, hy - 40 * S, 470 * S
    sun, d = canvas()
    d.pieslice([(cx - R) * SS, (cy - R) * SS, (cx + R) * SS, (cy + R) * SS], 180, 360, fill=255)
    d.rectangle([(cx - R) * SS, cy * SS, (cx + R) * SS, hy * SS], fill=255)
    # cut stripes, thicker toward the horizon
    for i in range(7):
        y = hy - (30 + i * 56) * S
        d.rectangle([0, y * SS, W * SS, (y + (24 - i * 3) * S) * SS], fill=0)
    acc = ink(acc, sun)
    g, d = canvas()
    vx = W / 2 * SS
    for i in range(-40, 41):
        d.line([vx, hy * SS, vx + i * 210 * S * SS, H * SS], fill=255, width=int(3 * SS))
    for n in range(28):  # fewer rows: no grey fade allowed, so density does the fading
        y = hy + (H - hy) / (1 + n * 0.55)
        d.line([0, y * SS, W * SS, y * SS], fill=255, width=int(3 * SS))
    gm = m(g)
    yy = np.arange(H)[:, None, None]
    gm = gm * (yy >= hy + 110 * S)
    acc = F.paint(acc, gm, BLACK)
    hl, d = canvas()
    d.line([0, hy * SS, W * SS, hy * SS], fill=255, width=int(6 * SS))
    acc = ink(acc, hl)
    mi = mark_img(cx, cy - 60 * S, 250 * S, 24 * S)
    halo, d = canvas()
    mark(d, cx * SS, (cy - 60 * S) * SS, 250 * S * SS, int(56 * S * SS))
    acc = ink(acc, halo, WHITE)  # white gap so the mark separates from the sun
    acc = ink(acc, mi)
    finish(acc, "whiteout-01-mono-horizon")


# ---------- 2. Halftone ----------
def halftone():
    acc = blank()
    step = 40 * S
    dots, d = canvas()
    cx, cy = W / 2, H / 2
    for gy in np.arange(step / 2, H + step, step):
        for gx in np.arange(step / 2, W + step, step):
            # field: dense in one corner, fading across, with a soft wave
            t = (gx / W * 0.6 + gy / H * 0.8) / 1.4
            t += 0.08 * math.sin(gx / (300 * S)) * math.cos(gy / (380 * S))
            r = max(0.0, (t - 0.25) / 0.75) * step * 0.52
            dc = math.hypot(gx - cx, gy - cy)
            if dc < 430 * S:
                r = 0
            elif dc < 560 * S:
                r *= (dc - 430 * S) / (130 * S)
            if r > 1.2:
                d.ellipse([(gx - r) * SS, (gy - r) * SS, (gx + r) * SS, (gy + r) * SS], fill=255)
    acc = ink(acc, dots)
    acc = ink(acc, mark_img(cx, cy, 260 * S, 26 * S))
    finish(acc, "whiteout-02-halftone")


# ---------- 3. Mono Hex ----------
def hexmono():
    rnd = random.Random(5)
    acc = blank()
    R = 74 * S
    hw = math.sqrt(3) * R
    focus = np.array([W * (0.5 if F.VERT else 0.3), H * 0.5])
    lines, dl = canvas()
    fills, df = canvas()
    row, y = 0, -R
    while y < H + R:
        x = -hw + (hw / 2 if row % 2 else 0)
        while x < W + hw:
            pts = [((x + R * 0.92 * math.cos(math.radians(60 * k + 30))) * SS,
                    (y + R * 0.92 * math.sin(math.radians(60 * k + 30))) * SS) for k in range(6)]
            dist = float(np.linalg.norm(np.array([x, y]) - focus))
            if dist >= 330 * S:
                dl.polygon(pts, outline=255, width=int(2 * SS))
                k = math.exp(-(dist / (700 * S)) ** 2)
                if rnd.random() < k * 0.5 or rnd.random() < 0.035:
                    df.polygon(pts, fill=255)
            x += hw
        y += R * 1.5
        row += 1
    acc = ink(acc, lines)
    acc = ink(acc, fills)
    acc = ink(acc, mark_img(*focus, 175 * S, 18 * S))
    finish(acc, "whiteout-03-mono-hex")


# ---------- 4. Ink Sprinkles ----------
def sprinkles():
    rnd = random.Random(21)
    acc = blank()
    img, d = canvas()
    cx, cy = W / 2, H / 2
    n = 0
    while n < int(420 * (W * H) / (3840 * 2160)):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        if math.hypot(x - cx, y - cy) < 520 * S:
            continue
        n += 1
        s = rnd.uniform(14, 28) * S
        X, Y = x * SS, y * SS
        kind = rnd.random()
        if kind < 0.45:
            a = rnd.uniform(0, math.pi)
            L, w = s * 1.6 * SS, s * 0.45 * SS
            dx, dy = math.cos(a) * L, math.sin(a) * L
            d.line([X - dx, Y - dy, X + dx, Y + dy], fill=255, width=int(w))
            for ex, ey in ((X - dx, Y - dy), (X + dx, Y + dy)):
                d.ellipse([ex - w / 2, ey - w / 2, ex + w / 2, ey + w / 2], fill=255)
        elif kind < 0.68:
            r = s * 0.55 * SS
            d.ellipse([X - r, Y - r, X + r, Y + r], fill=255)
        elif kind < 0.88:
            d.ellipse([X - s * SS, Y - s * SS, X + s * SS, Y + s * SS], outline=255, width=int(s * 0.35 * SS))
        else:
            for off in (-0.45, 0.45):
                ox = X + off * s * SS
                d.line([ox - s * 0.5 * SS, Y + s * SS, ox + s * 0.5 * SS, Y - s * SS], fill=255, width=int(s * 0.32 * SS))
    acc = ink(acc, img)
    acc = ink(acc, mark_img(cx, cy, 280 * S, 30 * S))
    finish(acc, "whiteout-04-ink-sprinkles")


# ---------- 5. Mono Contour ----------
def contour():
    rng = np.random.default_rng(12)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    f = np.zeros((H, W), np.float32)
    for _ in range(14):
        cx, cy = rng.uniform(-0.1, 1.1) * W, rng.uniform(-0.1, 1.1) * H
        s = rng.uniform(300, 950) * S
        f += rng.uniform(-1, 1.4) * np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * s * s)))
    v = f * 22
    gy, gx = np.gradient(v)
    gm = np.sqrt(gx * gx + gy * gy) + 1e-6
    lvl = np.round(v)
    dist = np.abs(v - lvl) / gm
    width = np.where(lvl.astype(int) % 5 == 0, 2.6, 1.2)
    a = np.clip(1 - (dist - width) / 1.0, 0, 1)[..., None]
    acc = F.paint(blank(), a, BLACK)
    # clear a white plate in the corner for the mark
    px, py = W - 260 * S, H - 260 * S
    plate, d = canvas()
    r = 150 * S
    d.ellipse([(px - r) * SS, (py - r) * SS, (px + r) * SS, (py + r) * SS], fill=255)
    acc = ink(acc, plate, WHITE)
    acc = ink(acc, mark_img(px, py, 80 * S, 10 * S))
    finish(acc, "whiteout-05-mono-contour")


# ---------- 6. Glitch Ink ----------
def glitch():
    rnd = random.Random(4)
    acc = blank()
    r, w = 430 * S, 34 * S
    cx, cy = W / 2, H / 2 - 90 * S
    # two hollow echoes (outline only) left and right, solid black core
    for off in (-26 * S, 26 * S):
        full, d = canvas()
        mark(d, (cx + off) * SS, cy * SS, r * SS, int(w * SS))
        inner, d2 = canvas()
        mark(d2, (cx + off) * SS, cy * SS, r * SS, int((w - 8 * S) * SS))
        echo = np.clip(m(full) - m(inner), 0, 1)
        acc = F.paint(acc, echo, BLACK)
    halo, d = canvas()
    mark(d, cx * SS, cy * SS, r * SS, int((w + 16 * S) * SS))
    acc = ink(acc, halo, WHITE)
    acc = ink(acc, mark_img(cx, cy, r, w))
    font = ImageFont.truetype(SILK, int(140 * S))
    txt = "NULL OS"
    tw = font.getlength(txt)
    ty = cy + r + 170 * S
    T = Image.new("L", (W, H), 0)
    ImageDraw.Draw(T).text((W / 2 - tw / 2, ty), txt, font=font, fill=255)
    acc = F.paint(acc, m(T), BLACK)
    for _ in range(10):
        y0 = rnd.randrange(int(cy - r - 60 * S), int(ty + 150 * S))
        hgt = int(rnd.choice((6, 10, 18, 30, 50)) * S)
        sh = rnd.choice((-1, 1)) * rnd.randint(20, 110)
        x0, x1 = int(max(0, cx - r - 200 * S)), int(min(W, cx + r + 200 * S))
        acc[y0:y0 + hgt, x0:x1] = np.roll(acc[y0:y0 + hgt, x0:x1], sh, axis=1)
    finish(acc, "whiteout-06-glitch-ink")


if __name__ == "__main__":
    for name in sys.argv[2:] or ["horizon", "halftone", "hexmono", "sprinkles", "contour", "glitch"]:
        globals()[name]()
