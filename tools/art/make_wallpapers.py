#!/usr/bin/env python3
"""Null OS wallpapers — Neon Lab style. Renders 3840x2160 PNGs.

Neon rule: everything quiet grey/steel at rest; cyan only where something is "live",
pink as the rare secondary accent.
"""
import math, random, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import os
VERT = os.environ.get("VERTICAL") == "1"
W, H = (2160, 3840) if VERT else (3840, 2160)
SUFFIX = "-vertical" if VERT else ""
SS = 2  # supersample factor for line art
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "out")
OUT.mkdir(parents=True, exist_ok=True)
FONTS = Path(__file__).resolve().parent / "fonts"
SILK = str(FONTS / "Silkscreen-Regular.ttf")
VT = str(FONTS / "VT323-Regular.ttf")

BG = (10, 10, 15)
CYAN = (0, 229, 255)
PINK = (255, 46, 136)
GREEN = (61, 255, 122)
WHITE = (235, 242, 255)
STEEL = (34, 42, 62)
STEEL_HI = (52, 64, 92)


# ---------- compositing helpers ----------
def base(center=(17, 20, 32), cx=0.5, cy=0.5):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx / W - cx) * 1.6) ** 2 + (yy / H - cy) ** 2)
    t = np.clip(d / 0.85, 0, 1)[..., None]
    c0 = np.array(center, np.float32) / 255
    c1 = np.array(BG, np.float32) / 255
    return c0 * (1 - t) + c1 * t


def layer(ss=True):
    size = (W * SS, H * SS) if ss else (W, H)
    img = Image.new("RGB", size, (0, 0, 0))
    return img, ImageDraw.Draw(img)


def down(img):
    return img.resize((W, H), Image.LANCZOS) if img.size != (W, H) else img


def arr(img):
    return np.asarray(img, np.float32) / 255


def glow(acc, img, core=1.0, halos=((6, 0.7), (24, 0.45), (80, 0.3))):
    img = down(img)
    acc += arr(img) * core
    for r, s in halos:
        acc += arr(img.filter(ImageFilter.GaussianBlur(r))) * s
    return acc


def finish(acc, name, scan=False, vignette=0.35):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = 1 - vignette * np.clip(((xx / W - 0.5) ** 2 + (yy / H - 0.5) ** 2) * 2.2, 0, 1)
    acc = acc * v[..., None]
    if scan:
        acc[::4] *= 0.86
    acc = 1 - np.exp(-acc * 1.04)  # soft highlight roll-off
    acc += (np.random.default_rng(7).random(acc.shape, np.float32) - 0.5) / 255 * 1.5  # dither
    out = Image.fromarray((np.clip(acc, 0, 1) * 255 + 0.5).astype(np.uint8))
    path = OUT / f"{name}{SUFFIX}.png"
    out.save(path, optimize=True)
    print("wrote", path)
    return out


def scale(c, k):
    return tuple(int(max(0, min(255, v * k))) for v in c)


def mark(d, cx, cy, r, w, color):
    """The Null mark: a ring crossed by two parallel slashes."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color, width=w)
    a = math.radians(62)
    dx, dy = math.cos(a), -math.sin(a)
    L = 1.32 * r
    for off in (-0.27 * r, 0.27 * r):
        ox = cx + off
        d.line([ox - dx * L, cy - dy * L, ox + dx * L, cy + dy * L], fill=color, width=w)


# ---------- 1. Grid Horizon ----------
def horizon():
    acc = base(center=(20, 18, 34), cy=0.6)
    hy = int(H * 0.62)
    # sky haze: pink low and wide, cyan tight on the horizon
    haze, d = layer(False)
    d.rectangle([0, hy - 6, W, hy + 6], fill=scale(PINK, 0.35))
    acc += arr(haze.filter(ImageFilter.GaussianBlur(160))) * 0.9

    floor, d = layer()
    vx = W / 2 * SS
    for i in range(-40, 41):
        xb = vx + i * 210 * SS
        d.line([vx, hy * SS, xb, H * SS], fill=STEEL_HI, width=2 * SS)
    for n in range(0, 60):
        z = 1 + n * 0.55
        y = hy + (H - hy) / z
        d.line([0, y * SS, W * SS, y * SS], fill=STEEL_HI, width=2 * SS)
    f = arr(down(floor))
    yy = np.arange(H, dtype=np.float32)[:, None, None]
    fade = np.clip((yy - hy) / (H - hy), 0, 1) ** 0.8
    acc += f * (0.12 + 0.88 * fade) * (yy > hy)

    line, d = layer()
    d.line([0, hy * SS, W * SS, hy * SS], fill=CYAN, width=3 * SS)
    acc = glow(acc, line, core=0.9, halos=((4, 0.8), (20, 0.5), (90, 0.35)))

    r, cy = 300, hy - 420
    m, d = layer()
    mark(d, W / 2 * SS, cy * SS, r * SS, 22 * SS, WHITE)
    mc, dc = layer()
    mark(dc, W / 2 * SS, cy * SS, r * SS, 22 * SS, CYAN)
    acc = glow(acc, mc, core=0.0, halos=((10, 0.9), (40, 0.6), (140, 0.4)))
    acc += arr(down(m)) * 0.95
    # faint reflection on the floor
    refl = down(mc).transpose(Image.FLIP_TOP_BOTTOM)
    shift = 2 * hy - H
    rr = np.zeros((H, W, 3), np.float32)
    ra = arr(refl.filter(ImageFilter.GaussianBlur(14)))
    rr[max(0, shift):] = ra[: H - max(0, shift)]
    rr[: hy] = 0
    acc += rr * 0.18
    finish(acc, "01-grid-horizon")


# ---------- 2. Circuit ----------
def circuit():
    rnd = random.Random(42)
    acc = base()
    g = 48
    cols, rows = W // g + 1, H // g + 1
    occ = np.zeros((cols + 2, rows + 2), bool)
    cw, ch = 9, 6  # chip size in cells
    c0x, c0y = cols // 2 - cw // 2, rows // 2 - ch // 2
    occ[c0x - 1 : c0x + cw + 2, c0y - 1 : c0y + ch + 2] = True

    quiet, dq = layer()
    lit, dl = layer()
    dirs = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]

    def walk(x, y, di, steps, color, draw, w=3):
        pts = [(x, y)]
        for _ in range(steps):
            if rnd.random() < 0.12:
                di = (di + rnd.choice((-1, 1))) % 8
            nx, ny = x + dirs[di][0], y + dirs[di][1]
            if not (0 <= nx < cols and 0 <= ny < rows) or occ[nx, ny]:
                break
            occ[nx, ny] = True
            x, y = nx, ny
            pts.append((x, y))
        if len(pts) < 3:
            return
        p = [(px * g * SS, py * g * SS) for px, py in pts]
        draw.line(p, fill=color, width=w * SS, joint="curve")
        ex, ey = p[-1]
        rr = 7 * SS
        draw.ellipse([ex - rr, ey - rr, ex + rr, ey + rr], outline=color, width=3 * SS)
        return p[-1]

    # pins radiating from the chip
    pins = []
    for i in range(cw + 1):
        pins += [(c0x + i, c0y - 1, 6), (c0x + i, c0y + ch + 1, 2)]
    for j in range(ch + 1):
        pins += [(c0x - 1, c0y + j, 4), (c0x + cw + 1, c0y + j, 0)]
    lit_pins = set(rnd.sample(range(len(pins)), 5))
    pink_pin = rnd.choice([i for i in range(len(pins)) if i not in lit_pins])
    for i, (x, y, di) in enumerate(pins):
        occ[x, y] = False
        if i in lit_pins:
            end = walk(x, y, di, rnd.randint(18, 40), CYAN, dl)
            if end:
                ex, ey = end
                rr = 5 * SS
                dl.ellipse([ex - rr, ey - rr, ex + rr, ey + rr], fill=GREEN)
        elif i == pink_pin:
            walk(x, y, di, rnd.randint(14, 30), PINK, dl)
        else:
            walk(x, y, di, rnd.randint(8, 45), STEEL_HI, dq)
    # background traces
    for _ in range(900):
        x, y = rnd.randrange(cols), rnd.randrange(rows)
        if not occ[x, y]:
            occ[x, y] = True
            walk(x, y, rnd.randrange(8), rnd.randint(4, 30), STEEL, dq, w=2)

    acc += arr(down(quiet))
    acc = glow(acc, lit, core=1.0)

    # chip
    chip, dc = layer()
    x0, y0 = (c0x - 0.4) * g * SS, (c0y - 0.4) * g * SS
    x1, y1 = (c0x + cw + 0.4) * g * SS, (c0y + ch + 0.4) * g * SS
    dc.rounded_rectangle([x0, y0, x1, y1], radius=18 * SS, fill=(14, 17, 26))
    acc_chip = arr(down(chip))
    mask = acc_chip.sum(-1, keepdims=True) > 0
    acc = np.where(mask, acc_chip + 0.0, acc)
    edge, de = layer()
    de.rounded_rectangle([x0, y0, x1, y1], radius=18 * SS, outline=CYAN, width=3 * SS)
    acc = glow(acc, edge, core=0.8, halos=((6, 0.5), (30, 0.3)))
    m, dm = layer()
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    mark(dm, cx, cy, 82 * SS, 9 * SS, WHITE)
    acc = glow(acc, m, core=0.95, halos=((8, 0.35), (30, 0.25)))
    finish(acc, "02-circuit")


# ---------- 3. Hex Mesh ----------
def hexmesh():
    rnd = random.Random(3)
    acc = base(cx=0.3)
    R = 74
    hw = math.sqrt(3) * R
    focus = np.array([W * 0.3, H * 0.5])
    quiet, dq = layer()
    lit, dl = layer()
    fill, df = layer()
    pink_done = False
    row = 0
    y = -R
    while y < H + R:
        x = -hw + (hw / 2 if row % 2 else 0)
        while x < W + hw:
            pts = [
                ((x + R * 0.94 * math.cos(math.radians(60 * k + 30))) * SS,
                 (y + R * 0.94 * math.sin(math.radians(60 * k + 30))) * SS)
                for k in range(6)
            ]
            dist = np.linalg.norm(np.array([x, y]) - focus)
            k = math.exp(-(dist / 620) ** 2) * (0.55 + 0.45 * rnd.random())
            if rnd.random() < 0.012:
                k = max(k, 0.5 + 0.4 * rnd.random())
            if k > 0.18 and dist > 320:
                dl.polygon(pts, outline=scale(CYAN, k), width=3 * SS)
                df.polygon(pts, fill=scale(CYAN, k * 0.10))
            elif not pink_done and 1300 < dist < 1500 and rnd.random() < 0.06 and x > W * 0.55:
                dl.polygon(pts, outline=PINK, width=3 * SS)
                df.polygon(pts, fill=scale(PINK, 0.12))
                pink_done = True
            else:
                dq.polygon(pts, outline=STEEL, width=2 * SS)
                if rnd.random() < 0.02:
                    cx, cy = x * SS, y * SS
                    rr = 4 * SS
                    dq.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=scale(GREEN, 0.55))
            x += hw
        y += R * 1.5
        row += 1
    acc += arr(down(quiet))
    acc += arr(down(fill))
    acc = glow(acc, lit, core=1.0, halos=((5, 0.6), (22, 0.4), (70, 0.25)))
    m, dm = layer()
    mark(dm, focus[0] * SS, focus[1] * SS, 170 * SS, 14 * SS, WHITE)
    mc, dmc = layer()
    mark(dmc, focus[0] * SS, focus[1] * SS, 170 * SS, 14 * SS, CYAN)
    acc = glow(acc, mc, core=0.0, halos=((10, 0.7), (40, 0.45)))
    acc += arr(down(m))
    finish(acc, "03-hex-mesh")


# ---------- 4. Signal Rain ----------
def rain():
    rnd = random.Random(11)
    acc = base()
    font = ImageFont.truetype(VT, 46)
    chars = "0123456789ABCDEF//<>{}[]#$%&*+=:;"
    cw, chh = 30, 40
    cols, rows = W // cw + 1, H // chh + 1
    quiet, dq = layer(False)
    lit, dl = layer(False)
    heads, dh = layer(False)
    for c in range(cols):
        x = c * cw
        for r in range(rows):  # dim static field
            if rnd.random() < 0.55:
                dq.text((x, r * chh), rnd.choice(chars), font=font, fill=scale(STEEL, 0.5 + rnd.random() * 0.6))
        for _ in range(rnd.choice((0, 1, 1, 2))):
            head = rnd.randrange(rows + 10)
            length = rnd.randint(6, 26)
            hot = rnd.random() < 0.13
            for i in range(length):
                r = head - i
                if 0 <= r < rows:
                    k = (1 - i / length) ** 1.6
                    ch = rnd.choice(chars)
                    if hot:
                        if i == 0:
                            dh.text((x, r * chh), ch, font=font, fill=WHITE)
                        else:
                            dl.text((x, r * chh), ch, font=font, fill=scale(CYAN, 0.9 * k))
                    else:
                        dq.text((x, r * chh), ch, font=font, fill=scale(STEEL_HI, 0.6 + 1.2 * k))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    clear = 1 - 0.92 * np.exp(-(((xx - W / 2) / 520) ** 2 + ((yy - H / 2) / 520) ** 2) ** 1.6)
    clear = clear[..., None]
    acc += arr(quiet) * clear
    l2 = np.zeros_like(acc)
    l2 = glow(l2, lit, core=1.0, halos=((4, 0.6), (18, 0.35)))
    l2 = glow(l2, heads, core=1.0, halos=((4, 0.9), (16, 0.6), (50, 0.3)))
    acc += l2 * clear
    m, dm = layer()
    mark(dm, W / 2 * SS, H / 2 * SS, 230 * SS, 16 * SS, WHITE)
    mc, dmc = layer()
    mark(dmc, W / 2 * SS, H / 2 * SS, 230 * SS, 16 * SS, CYAN)
    acc = glow(acc, mc, core=0.0, halos=((10, 0.8), (45, 0.5), (130, 0.3)))
    acc += arr(down(m))
    finish(acc, "04-signal-rain", scan=True)


# ---------- 5. Contour ----------
def contour():
    rng = np.random.default_rng(5)
    acc = base(cx=0.6)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    f = np.zeros((H, W), np.float32)
    for _ in range(16):
        cx, cy = rng.uniform(-0.1, 1.1) * W, rng.uniform(-0.1, 1.1) * H
        s = rng.uniform(250, 900)
        a = rng.uniform(-1, 1.4)
        f += a * np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * s * s)))
    f += 0.15 * np.sin(xx / 410 + 1.3) * np.cos(yy / 530)
    N = 26
    v = f * N
    gy, gx = np.gradient(v)
    gm = np.sqrt(gx * gx + gy * gy) + 1e-6
    lvl = np.round(v)
    dist = np.abs(v - lvl) / gm  # distance to nearest iso line in px
    index = (lvl.astype(int) % 5 == 0)
    width = np.where(index, 1.9, 1.1)
    a = np.clip(1 - (dist - width) / 1.0, 0, 1)
    col = np.where(index[..., None], np.array(STEEL_HI) / 255 * 1.25, np.array(STEEL) / 255 * 1.2)
    acc += a[..., None] * col
    # one live line: cyan
    target = np.percentile(lvl, 70)
    live = (lvl == target)
    la = np.clip(1 - (dist - 2.2) / 1.0, 0, 1) * live
    img = Image.fromarray((la[..., None] * np.array(CYAN)).astype(np.uint8))
    acc = glow(acc, img, core=0.9, halos=((5, 0.6), (24, 0.35), (80, 0.2)))
    # survey grid crosshairs + labels
    marks, dm = layer(False)
    font = ImageFont.truetype(VT, 34)
    rnd = random.Random(2)
    for gxp in range(240, W, 480):
        for gyp in range(240, H, 480):
            dm.line([gxp - 14, gyp, gxp + 14, gyp], fill=scale(STEEL_HI, 1.3), width=2)
            dm.line([gxp, gyp - 14, gxp, gyp + 14], fill=scale(STEEL_HI, 1.3), width=2)
            if rnd.random() < 0.35:
                dm.text((gxp + 12, gyp + 8), f"{rnd.randint(10,99):02d}-{chr(65+rnd.randint(0,7))}", font=font, fill=scale(STEEL_HI, 1.1))
    acc += arr(marks)
    # pink waypoint on the highest peak
    py, px = np.unravel_index(np.argmax(f[200:-200, 300:-300]), (H - 400, W - 600))
    py, px = py + 200, px + 300
    wp, dw = layer()
    s = SS
    dw.ellipse([(px - 22) * s, (py - 22) * s, (px + 22) * s, (py + 22) * s], outline=PINK, width=4 * s)
    dw.ellipse([(px - 5) * s, (py - 5) * s, (px + 5) * s, (py + 5) * s], fill=PINK)
    acc = glow(acc, wp, core=1.0, halos=((6, 0.6), (26, 0.4)))
    m, dmk = layer()
    mark(dmk, (W - 260) * SS, (H - 240) * SS, 70 * SS, 7 * SS, WHITE)
    acc = glow(acc, m, core=0.8, halos=((8, 0.3),))
    finish(acc, "05-contour")


# ---------- 6. Glitch Mark ----------
def glitch():
    rnd = random.Random(9)
    acc = base(center=(18, 18, 30))
    r, w = 470, 34
    cx, cy = W / 2, H / 2 - 90
    split = 16
    for color, off, k in ((CYAN, -split, 0.75), (PINK, split, 0.75)):
        L, d = layer()
        mark(d, (cx + off) * SS, cy * SS, r * SS, w * SS, color)
        acc = glow(acc, L, core=k, halos=((12, 0.5), (60, 0.3), (180, 0.18)))
    L, d = layer()
    mark(d, cx * SS, cy * SS, r * SS, w * SS, WHITE)
    acc += arr(down(L)) * 0.9
    font = ImageFont.truetype(SILK, 120)
    txt = "NULL OS"
    tw = font.getlength(txt)
    ty = cy + r + 170
    for color, off, k in ((CYAN, -6, 0.8), (PINK, 6, 0.8), (WHITE, 0, 0.9)):
        T, dt = layer(False)
        dt.text((W / 2 - tw / 2 + off, ty), txt, font=font, fill=color)
        if color == WHITE:
            acc += arr(T) * k
        else:
            acc = glow(acc, T, core=k * 0.6, halos=((8, 0.4), (30, 0.2)))
    # tear lines: shift horizontal bands
    for _ in range(11):
        y0 = rnd.randrange(int(cy - r - 60), int(ty + 160))
        hgt = rnd.choice((6, 10, 18, 30, 52))
        sh = rnd.choice((-1, 1)) * rnd.randint(20, 120)
        acc[y0 : y0 + hgt] = np.roll(acc[y0 : y0 + hgt], sh, axis=1)
        if rnd.random() < 0.4:  # a few slices pick up a cyan tint, only near the mark
            x0, x1 = int(cx - r - 140 + sh), int(cx + r + 140 + sh)
            acc[y0 : y0 + hgt, max(0, x0) : x1] += np.array([0, 0.035, 0.05], np.float32)
    finish(acc, "06-glitch-mark", scan=True, vignette=0.45)


if __name__ == "__main__":
    which = sys.argv[2:] or ["horizon", "circuit", "hexmesh", "rain", "contour", "glitch"]
    for name in which:
        globals()[name]()
