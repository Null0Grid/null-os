#!/usr/bin/env python3
"""Null OS "Fun Mode" wallpapers — light pastel set: baby blue, pink, white.
Usage: python3 make_fun_wallpapers.py OUTDIR [pattern ...]   (VERTICAL=1 for 2160x3840)
"""
import math, os, random, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

VERT = os.environ.get("VERTICAL") == "1"
W, H = (2160, 3840) if VERT else (3840, 2160)
SUFFIX = "-vertical" if VERT else ""
SS = 2
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "fun")
OUT.mkdir(parents=True, exist_ok=True)
FONTS = Path(__file__).resolve().parent / "fonts"
SILK = str(FONTS / "Silkscreen-Regular.ttf")

WHITE = (255, 255, 255)
SNOW = (248, 251, 255)
BLUE = (137, 207, 240)       # baby blue
BLUE_LT = (200, 230, 250)
BLUE_DK = (78, 166, 226)     # lines / marks that need contrast
PINK = (255, 170, 205)       # baby pink
PINK_LT = (255, 218, 234)
PINK_DK = (255, 120, 178)
INK = (58, 70, 104)          # soft slate for shadows only


def c(col):
    return np.array(col, np.float32) / 255


def vgrad(top, bottom, t0=0.0, t1=1.0):
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    t = np.clip((y - t0) / (t1 - t0), 0, 1)
    return np.broadcast_to(c(top) * (1 - t) + c(bottom) * t, (H, W, 3)).copy()


def canvas():
    img = Image.new("L", (W * SS, H * SS), 0)
    return img, ImageDraw.Draw(img)


def m(img, blur=0):
    if img.size != (W, H):
        img = img.resize((W, H), Image.LANCZOS)
    if blur:
        img = img.filter(ImageFilter.GaussianBlur(blur))
    return np.asarray(img, np.float32)[..., None] / 255


def paint(acc, mask, col, op=1.0):
    a = mask * op
    if isinstance(col, tuple):
        col = c(col)
    return acc * (1 - a) + col * a


def shadow(acc, img, blur=18, dy=10, op=0.18, col=INK):
    sh = img.resize((W, H), Image.LANCZOS) if img.size != (W, H) else img
    sh = sh.transform(sh.size, Image.AFFINE, (1, 0, 0, 0, 1, -dy)).filter(ImageFilter.GaussianBlur(blur))
    return paint(acc, np.asarray(sh, np.float32)[..., None] / 255, col, op)


def mark(d, cx, cy, r, w, fill=255):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=fill, width=w)
    a = math.radians(62)
    dx, dy = math.cos(a), -math.sin(a)
    L = 1.32 * r
    for off in (-0.27 * r, 0.27 * r):
        ox = cx + off
        d.line([ox - dx * L, cy - dy * L, ox + dx * L, cy + dy * L], fill=fill, width=w)


def mark_img(cx, cy, r, w):
    img, d = canvas()
    mark(d, cx * SS, cy * SS, r * SS, int(round(w * SS)))
    return img


def finish(acc, name):
    acc = acc + (np.random.default_rng(3).random(acc.shape, np.float32) - 0.5) / 255 * 2
    out = Image.fromarray((np.clip(acc, 0, 1) * 255 + 0.5).astype(np.uint8))
    p = OUT / f"{name}{SUFFIX}.png"
    out.save(p, optimize=True)
    print("wrote", p)


S = min(W, H) / 2160  # scale factor so motifs stay the same size in both orientations


# ---------- 1. Pastel Horizon ----------
def horizon():
    hy = int(H * 0.62)
    acc = vgrad(BLUE, PINK_LT, 0.0, hy / H)
    floor = vgrad(SNOW, BLUE_LT, hy / H, 1.0)
    acc[hy:] = floor[hy:]
    # sun disc: pink->white, clipped at horizon
    cx, cy, R = W / 2, hy - 40 * S, 470 * S
    sun, d = canvas()
    d.ellipse([(cx - R) * SS, (cy - R) * SS, (cx + R) * SS, (cy + R) * SS], fill=255)
    sm = m(sun)
    yy = np.arange(H, dtype=np.float32)[:, None, None]
    t = np.clip((yy - (cy - R)) / (2 * R), 0, 1)
    suncol = c(PINK_LT) * (1 - t) + c(PINK_DK) * t
    sm[hy:] = 0
    acc = paint(acc, m(sun, 60) * (yy < hy), WHITE, 0.35)
    acc = acc * (1 - sm) + suncol * sm
    # sun stripes (retro cut lines)
    st, d = canvas()
    for i in range(6):
        y = hy - (40 + i * 52) * S
        d.rectangle([0, y * SS, W * SS, (y + (16 - i * 2) * S) * SS], fill=255)
    acc = paint(acc, m(st) * sm, PINK_LT, 1.0)
    # floor grid
    g, d = canvas()
    vx = W / 2 * SS
    for i in range(-40, 41):
        d.line([vx, hy * SS, vx + i * 210 * S * SS, H * SS], fill=255, width=int(3 * SS))
    for n in range(60):
        y = hy + (H - hy) / (1 + n * 0.55)
        d.line([0, y * SS, W * SS, y * SS], fill=255, width=int(3 * SS))
    fade = np.clip((yy - hy) / (H - hy), 0, 1) ** 0.7 * (yy > hy)
    acc = paint(acc, m(g) * (0.15 + 0.85 * fade), BLUE, 0.9)
    hl, d = canvas()
    d.line([0, hy * SS, W * SS, hy * SS], fill=255, width=int(5 * SS))
    acc = paint(acc, m(hl, 1), WHITE, 1.0)
    # mark on the sun
    mi = mark_img(cx, cy - 60 * S, 250 * S, 22 * S)
    acc = shadow(acc, mi, blur=18, dy=12, op=0.35, col=BLUE_DK)
    acc = paint(acc, m(mi), WHITE)
    finish(acc, "fun-01-pastel-horizon")


# ---------- 2. Cotton Candy ----------
def cotton():
    rnd = random.Random(8)
    acc = vgrad(SNOW, WHITE)
    for col in [PINK, BLUE, PINK_LT, BLUE, PINK, BLUE_LT, PINK, BLUE, WHITE, PINK_LT]:
        b, d = canvas()
        x, y = rnd.uniform(-0.1, 1.1) * W, rnd.uniform(-0.1, 1.1) * H
        r = rnd.uniform(450, 1000) * S
        d.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], fill=255)
        acc = paint(acc, m(b, 260 * S), col, 0.75)
    # tiny floating rings
    rings, d = canvas()
    for _ in range(40):
        x, y, r = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(10, 34) * S
        d.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], outline=255, width=int(5 * S * SS))
    acc = paint(acc, m(rings), WHITE, 0.8)
    mi = mark_img(W / 2, H / 2, 300 * S, 26 * S)
    acc = shadow(acc, mi, blur=30, dy=16, op=0.16, col=BLUE_DK)
    acc = paint(acc, m(mi), WHITE)
    finish(acc, "fun-02-cotton-candy")


# ---------- 3. Hex Pop ----------
def hexpop():
    rnd = random.Random(5)
    acc = vgrad(SNOW, (240, 247, 255))
    R = 74 * S
    hw = math.sqrt(3) * R
    focus = np.array([W * (0.5 if VERT else 0.3), H * 0.5])
    lines, dl = canvas()
    fb, dfb = canvas()
    fp, dfp = canvas()
    fw, dfw = canvas()
    row, y = 0, -R
    while y < H + R:
        x = -hw + (hw / 2 if row % 2 else 0)
        while x < W + hw:
            pts = [((x + R * 0.92 * math.cos(math.radians(60 * k + 30))) * SS,
                    (y + R * 0.92 * math.sin(math.radians(60 * k + 30))) * SS) for k in range(6)]
            dl.polygon(pts, outline=255, width=int(3 * SS))
            dist = float(np.linalg.norm(np.array([x, y]) - focus))
            k = math.exp(-(dist / (700 * S)) ** 2)
            p = rnd.random()
            if dist < 330 * S:
                dfw.polygon(pts, fill=255)
            elif p < k * 0.55 or p < 0.05:
                (dfb if rnd.random() < 0.55 else dfp).polygon(pts, fill=255)
            x += hw
        y += R * 1.5
        row += 1
    for img, col in ((fb, BLUE), (fp, PINK)):
        acc = shadow(acc, img, blur=10, dy=6, op=0.10)
        acc = paint(acc, m(img), col, 0.85)
    acc = paint(acc, m(fw), WHITE, 1.0)
    acc = paint(acc, m(lines), BLUE_LT, 0.9)
    mi = mark_img(*focus, 175 * S, 16 * S)
    acc = shadow(acc, mi, blur=14, dy=8, op=0.15, col=BLUE_DK)
    acc = paint(acc, m(mi), BLUE_DK)
    finish(acc, "fun-03-hex-pop")


# ---------- 4. Sprinkles ----------
def sprinkles():
    rnd = random.Random(21)
    acc = vgrad(WHITE, (255, 240, 247))
    cols = [PINK, BLUE, PINK_DK, BLUE_DK, PINK_LT, BLUE_LT]
    layers = {i: canvas() for i in range(len(cols))}
    cx, cy = W / 2, H / 2
    n = 0
    while n < int(520 * (W * H) / (3840 * 2160)):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        if math.hypot(x - cx, y - cy) < 520 * S:
            continue
        n += 1
        ci = rnd.randrange(len(cols))
        d = layers[ci][1]
        kind = rnd.random()
        s = rnd.uniform(14, 30) * S
        X, Y = x * SS, y * SS
        if kind < 0.45:  # sprinkle bar
            a = rnd.uniform(0, math.pi)
            L, w = s * 1.6 * SS, s * 0.55 * SS
            dx, dy = math.cos(a) * L, math.sin(a) * L
            d.line([X - dx, Y - dy, X + dx, Y + dy], fill=255, width=int(w))
            for ex, ey in ((X - dx, Y - dy), (X + dx, Y + dy)):
                d.ellipse([ex - w / 2, ey - w / 2, ex + w / 2, ey + w / 2], fill=255)
        elif kind < 0.7:  # dot
            d.ellipse([X - s * SS * 0.6, Y - s * SS * 0.6, X + s * SS * 0.6, Y + s * SS * 0.6], fill=255)
        elif kind < 0.88:  # ring
            d.ellipse([X - s * SS, Y - s * SS, X + s * SS, Y + s * SS], outline=255, width=int(s * 0.4 * SS))
        else:  # mini // mark
            for off in (-0.45, 0.45):
                ox = X + off * s * SS
                d.line([ox - s * 0.5 * SS, Y + s * SS, ox + s * 0.5 * SS, Y - s * SS], fill=255, width=int(s * 0.35 * SS))
    for i, col in enumerate(cols):
        img = layers[i][0]
        acc = shadow(acc, img, blur=6, dy=5, op=0.10)
        acc = paint(acc, m(img), col)
    mi = mark_img(cx + 14 * S, cy + 10 * S, 280 * S, 30 * S)
    acc = paint(acc, m(mi), BLUE, 1.0)
    mi2 = mark_img(cx - 6 * S, cy - 4 * S, 280 * S, 30 * S)
    acc = shadow(acc, mi2, blur=18, dy=12, op=0.12)
    acc = paint(acc, m(mi2), PINK_DK)
    finish(acc, "fun-04-sprinkles")


# ---------- 5. Pastel Contour ----------
def contour():
    rng = np.random.default_rng(12)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    f = np.zeros((H, W), np.float32)
    for _ in range(14):
        cx, cy = rng.uniform(-0.1, 1.1) * W, rng.uniform(-0.1, 1.1) * H
        s = rng.uniform(300, 950) * S
        f += rng.uniform(-1, 1.4) * np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * s * s)))
    N = 14
    v = f * N
    lvl = np.floor(v)
    lo, hi = lvl.min(), lvl.max()
    t = ((lvl - lo) / max(1, hi - lo))[..., None]
    # bands run pink -> white -> blue
    pal = np.where(t < 0.5, c(PINK) * (1 - t * 2) + c(WHITE) * (t * 2),
                   c(WHITE) * (1 - (t - 0.5) * 2) + c(BLUE) * ((t - 0.5) * 2))
    acc = pal * 0.85 + c(SNOW) * 0.15
    gy, gx = np.gradient(v)
    gm = np.sqrt(gx * gx + gy * gy) + 1e-6
    dist = np.abs(v - np.round(v)) / gm
    a = np.clip(1 - (dist - 1.6) / 1.0, 0, 1)[..., None]
    acc = paint(acc, a, WHITE, 0.95)
    mi = mark_img(W - 260 * S, H - 260 * S, 80 * S, 9 * S)
    acc = shadow(acc, mi, blur=8, dy=5, op=0.15)
    acc = paint(acc, m(mi), WHITE)
    finish(acc, "fun-05-pastel-contour")


# ---------- 6. Glitch Pop ----------
def glitch():
    rnd = random.Random(4)
    acc = vgrad(BLUE_LT, PINK_LT)
    r, w = 430 * S, 34 * S
    cx, cy = W / 2, H / 2 - 90 * S
    acc = paint(acc, m(mark_img(cx - 18 * S, cy, r, w)), BLUE_DK, 0.9)
    acc = paint(acc, m(mark_img(cx + 18 * S, cy, r, w)), PINK_DK, 0.9)
    core = mark_img(cx, cy, r, w)
    acc = paint(acc, m(core), WHITE)
    font = ImageFont.truetype(SILK, int(140 * S))
    txt = "NULL OS"
    tw = font.getlength(txt)
    ty = cy + r + 170 * S
    for col, off in ((PINK_DK, 6), (BLUE_DK, 0)):
        T = Image.new("L", (W, H), 0)
        ImageDraw.Draw(T).text((W / 2 - tw / 2 + off * S, ty), txt, font=font, fill=255)
        acc = paint(acc, m(T), col, 1.0)
    for _ in range(10):
        y0 = rnd.randrange(int(cy - r - 60 * S), int(ty + 150 * S))
        hgt = int(rnd.choice((6, 10, 18, 30, 50)) * S)
        sh = rnd.choice((-1, 1)) * rnd.randint(20, 110)
        x0, x1 = int(max(0, cx - r - 200 * S)), int(min(W, cx + r + 200 * S))
        acc[y0:y0 + hgt, x0:x1] = np.roll(acc[y0:y0 + hgt, x0:x1], sh, axis=1)
    acc[::4] = acc[::4] * 0.92 + 0.08  # soft white scanlines
    finish(acc, "fun-06-glitch-pop")


if __name__ == "__main__":
    for name in sys.argv[2:] or ["horizon", "cotton", "hexpop", "sprinkles", "contour", "glitch"]:
        globals()[name]()
