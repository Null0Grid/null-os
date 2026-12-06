#!/usr/bin/env python3
"""Null OS phone wallpapers (1440x3200, 20:9) — one per mode.
Top ~35% kept quiet for the lock-screen clock; the Null mark sits low-middle.
Usage: python3 make_phone.py OUTDIR
"""
import math, random, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, SS = 1440, 3200, 2
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "phone")
OUT.mkdir(parents=True, exist_ok=True)
VT = str(Path(__file__).resolve().parent / "fonts" / "VT323-Regular.ttf")
MX, MY = W / 2, H * 0.62  # mark position


def col(c):
    return np.array(c, np.float32) / 255


def canvas():
    im = Image.new("L", (W * SS, H * SS), 0)
    return im, ImageDraw.Draw(im)


def m(im, blur=0):
    im = im.resize((W, H), Image.LANCZOS)
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    return np.asarray(im, np.float32)[..., None] / 255


def paint(acc, mask, c, op=1.0):
    a = mask * op
    return acc * (1 - a) + col(c) * a


def add(acc, mask, c, k=1.0):
    return acc + mask * col(c) * k


def mark(d, cx, cy, r, w):
    d.ellipse([(cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS], outline=255, width=int(w * SS))
    a = math.radians(62)
    dx, dy = math.cos(a), -math.sin(a)
    L = 1.32 * r
    for off in (-0.27 * r, 0.27 * r):
        ox = cx + off
        d.line([(ox - dx * L) * SS, (cy - dy * L) * SS, (ox + dx * L) * SS, (cy + dy * L) * SS],
               fill=255, width=int(w * SS))


def save(acc, name, gray=False):
    acc = acc + (np.random.default_rng(1).random(acc.shape, np.float32) - 0.5) / 255 * 1.5
    im = Image.fromarray((np.clip(acc, 0, 1) * 255 + 0.5).astype(np.uint8))
    if gray:
        im = im.convert("L")
    p = OUT / f"{name}.png"
    im.save(p, optimize=True)
    print("wrote", p)


yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)


# ---------- Focus: Uplink ----------
def uplink():
    rnd = random.Random(3)
    t = np.clip(yy / H, 0, 1)[..., None]
    acc = col((10, 10, 15)) * (1 - t) + col((16, 18, 32)) * t
    acc = acc + np.exp(-(((xx - MX) / 600) ** 2 + ((yy - MY) / 700) ** 2))[..., None] * col((10, 14, 28))
    # faint glyph columns on the sides, fading toward the centre and the top
    g = Image.new("L", (W, H))
    gd = ImageDraw.Draw(g)
    f = ImageFont.truetype(VT, 40)
    for cx in range(0, W, 30):
        for cy in range(0, H, 40):
            if rnd.random() < 0.4:
                gd.text((cx, cy), rnd.choice("0123456789ABCDEF//<>#"), font=f, fill=int(40 + rnd.random() * 50))
    side = np.clip(np.abs(xx - MX) / 600, 0, 1) * np.clip((yy - H * 0.3) / (H * 0.3), 0, 1)
    acc = add(acc, np.asarray(g, np.float32)[..., None] / 255 * side[..., None], (52, 64, 92), 1.0)
    # radar rings around the mark
    rings, d = canvas()
    for i, r in enumerate(range(300, 1500, 130)):
        d.ellipse([(MX - r) * SS, (MY - r) * SS, (MX + r) * SS, (MY + r) * SS], outline=255, width=int(3 * SS))
    fade = np.exp(-np.sqrt((xx - MX) ** 2 + (yy - MY) ** 2) / 520)[..., None]
    acc = add(acc, m(rings) * fade, (0, 229, 255), 0.55)
    # the uplink beam
    beam, d = canvas()
    d.line([MX * SS, (MY + 260) * SS, MX * SS, H * SS], fill=255, width=int(4 * SS))
    bm = m(beam)
    acc = add(acc, bm, (0, 229, 255), 1.0)
    acc = add(acc, m(beam.copy(), 14), (0, 229, 255), 0.9)
    acc = add(acc, m(beam.copy(), 50), (0, 229, 255), 0.5)
    # packets on the beam
    pk, d = canvas()
    for y in np.arange(MY + 360, H, 170):
        d.rectangle([(MX - 9) * SS, y * SS, (MX + 9) * SS, (y + 18) * SS], fill=255)
    acc = add(acc, m(pk), (255, 46, 136), 1.0)
    acc = add(acc, m(pk, 10), (255, 46, 136), 0.8)
    # the mark: white core with cyan bloom
    mk, d = canvas()
    mark(d, MX, MY, 190, 16)
    mm = m(mk)
    for b, k in ((10, 0.9), (40, 0.6), (120, 0.4)):
        acc = add(acc, m(mk.copy(), b), (0, 229, 255), k)
    acc = 1 - np.exp(-acc * 1.04)
    acc = paint(acc, mm, (240, 246, 255))
    save(acc, "phone-focus-uplink")


# ---------- Fun: Bubble Pop ----------
def bubbles():
    rnd = random.Random(14)
    t = np.clip(yy / H, 0, 1)[..., None]
    acc = col((200, 230, 250)) * (1 - t) + col((255, 214, 234)) * t
    for c in [(255, 170, 205), (137, 207, 240), (255, 255, 255), (255, 170, 205), (137, 207, 240)]:
        b, d = canvas()
        x, y, r = rnd.uniform(0, W), rnd.uniform(H * 0.3, H), rnd.uniform(400, 800)
        d.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], fill=255)
        acc = paint(acc, m(b, 200), c, 0.6)
    placed = []
    n = 0
    while n < 34:
        x, y = rnd.uniform(0, W), rnd.uniform(H * 0.34, H)
        r = rnd.uniform(30, 150) * (0.5 + y / H)
        if math.hypot(x - MX, y - MY) < 330 + r or any(math.hypot(x - a, y - b) < r + c + 12 for a, b, c in placed):
            continue
        placed.append((x, y, r))
        n += 1
        tint = rnd.choice([(137, 207, 240), (255, 170, 205)])
        fill, d = canvas()
        d.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], fill=255)
        acc = paint(acc, m(fill), tint, 0.22)
        rim, d = canvas()
        d.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], outline=255, width=int(max(3, r * 0.05) * SS))
        acc = paint(acc, m(rim), (255, 255, 255), 0.9)
        hl, d = canvas()
        d.arc([(x - r * 0.7) * SS, (y - r * 0.7) * SS, (x + r * 0.7) * SS, (y + r * 0.7) * SS], 200, 250,
              fill=255, width=int(max(3, r * 0.09) * SS))
        acc = paint(acc, m(hl), (255, 255, 255), 0.95)
    # mark: white with a pink drop shadow
    mk, d = canvas()
    mark(d, MX, MY, 210, 22)
    sh = Image.new("L", mk.size)
    sh.paste(mk, (0, 16 * SS))
    acc = paint(acc, m(sh, 14), (255, 120, 178), 0.45)
    acc = paint(acc, m(mk), (255, 255, 255))
    save(acc, "phone-fun-bubble-pop")


# ---------- Whiteout: Ripple ----------
def ripple():
    acc = np.ones((H, W, 3), np.float32)
    rr, d = canvas()
    r = 290
    i = 0
    while r < MY - H * 0.33:
        w = 4 + 10 * (0.5 + 0.5 * math.sin(i * 0.55))  # line weight swells and thins
        d.ellipse([(MX - r) * SS, (MY - r) * SS, (MX + r) * SS, (MY + r) * SS], outline=255, width=int(w * SS))
        r += 46 + i * 1.5
        i += 1
    # keep the clock zone clean: rings stop at the top third
    mask = m(rr)
    acc = paint(acc, mask, (0, 0, 0))
    mk, d = canvas()
    mark(d, MX, MY, 200, 20)
    acc = paint(acc, m(mk), (0, 0, 0))
    save(acc, "phone-whiteout-ripple", gray=True)


if __name__ == "__main__":
    uplink()
    bubbles()
    ripple()
    ims = [Image.open(OUT / f"{n}.png").convert("RGB").resize((360, 800), Image.LANCZOS)
           for n in ("phone-focus-uplink", "phone-fun-bubble-pop", "phone-whiteout-ripple")]
    sheet = Image.new("RGB", (360 * 3 + 40, 820), (128, 128, 128))
    for i, im in enumerate(ims):
        sheet.paste(im, (10 + i * 370, 10))
    sheet.save(OUT / "00-preview-phone.png")
