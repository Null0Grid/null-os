#!/usr/bin/env python3
"""Null OS Focus Mode — original anime-girl wallpapers (3840x2160), Neon Lab style.
Usage: python3 make_anime.py OUTDIR [nightshift|signal ...]
"""
import io, random, sys
import numpy as np
import cairosvg
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import make_wallpapers as MW
from make_wallpapers import W, H, base, glow, finish, CYAN, PINK, GREEN, STEEL, STEEL_HI, VT

INK = "#07070c"


def svg_rgba(body, defs=""):
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
         f"<defs>{defs}</defs>{body}</svg>")
    png = cairosvg.svg2png(bytestring=s.encode(), output_width=W, output_height=H)
    return np.asarray(Image.open(io.BytesIO(png)).convert("RGBA"), np.float32) / 255


def over(acc, rgba):
    a = rgba[..., 3:4]
    return acc * (1 - a) + rgba[..., :3] * a


def neon(acc, rgba, core=1.0, halos=((5, 0.7), (22, 0.45), (80, 0.3))):
    img = Image.fromarray((rgba[..., :3] * rgba[..., 3:4] * 255).astype(np.uint8))
    return glow(acc, img, core=core, halos=halos)


def rain(acc, rnd, n=1400, alpha=0.10):
    r = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(r)
    for _ in range(n):
        x, y = rnd.uniform(-200, W), rnd.uniform(-200, H)
        L = rnd.uniform(40, 120)
        c = (140, 160, 200) if rnd.random() > 0.06 else CYAN
        d.line([x, y, x + L * 0.18, y + L], fill=c, width=2)
    return acc + np.asarray(r, np.float32) / 255 * alpha


def skyline(rnd, base_y, max_h, count, col, lit_p, lit_cols, x0=0, x1=W):
    """returns (svg body for buildings, svg body for lit windows)"""
    bodies, lights = [], []
    x = x0 - 40
    while x < x1:
        w = rnd.uniform(90, 260)
        h = rnd.uniform(0.25, 1.0) * max_h
        top = base_y - h
        bodies.append(f'<rect x="{x:.0f}" y="{top:.0f}" width="{w:.0f}" height="{h + 400:.0f}" fill="{col}"/>')
        if rnd.random() < 0.3:  # antenna
            ax = x + w * rnd.uniform(0.3, 0.7)
            bodies.append(f'<rect x="{ax:.0f}" y="{top - 90:.0f}" width="6" height="90" fill="{col}"/>')
            if rnd.random() < 0.6:
                lights.append(f'<circle cx="{ax + 3:.0f}" cy="{top - 92:.0f}" r="6" fill="#ff2e88"/>')
        for wy in np.arange(top + 24, base_y - 10, 34):
            for wx in np.arange(x + 14, x + w - 18, 26):
                if rnd.random() < lit_p:
                    c = rnd.choice(lit_cols)
                    lights.append(f'<rect x="{wx:.0f}" y="{wy:.0f}" width="12" height="16" fill="{c}"/>')
        x += w + rnd.uniform(0, 30)
    return "".join(bodies), "".join(lights)


def null_mark_svg(cx, cy, r, w, col):
    import math
    a = math.radians(62)
    dx, dy = math.cos(a), -math.sin(a)
    L = 1.32 * r
    s = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{col}" stroke-width="{w}"/>'
    for off in (-0.27 * r, 0.27 * r):
        ox = cx + off
        s += (f'<line x1="{ox - dx * L:.1f}" y1="{cy - dy * L:.1f}" x2="{ox + dx * L:.1f}" y2="{cy + dy * L:.1f}" '
              f'stroke="{col}" stroke-width="{w}" stroke-linecap="round"/>')
    return s


# ---------------- Option 1: Night Shift ----------------
def nightshift():
    rnd = random.Random(77)
    acc = base(center=(22, 20, 40), cx=0.55, cy=0.55)
    # moon ring = Null mark, huge and faint in the sky
    acc = neon(acc, svg_rgba(null_mark_svg(1500, 700, 330, 10, "#ff2e88")), core=0.35,
               halos=((10, 0.35), (60, 0.3), (200, 0.25)))
    # far skyline (very dim), near skyline
    far_b, far_l = skyline(rnd, 1780, 700, 0, "#10131f", 0.05, ["#2a7f8f", "#4a3050"])
    acc = over(acc, svg_rgba(far_b))
    acc = neon(acc, svg_rgba(far_l), core=0.5, halos=((4, 0.3),))
    near_b, near_l = skyline(rnd, 1900, 900, 0, "#0b0d16", 0.07, ["#00e5ff", "#ff2e88", "#8b92a8", "#8b92a8"])
    acc = over(acc, svg_rgba(near_b))
    acc = neon(acc, svg_rgba(near_l), core=0.7, halos=((4, 0.5), (18, 0.3)))
    # billboard with the Null mark
    bb = '<rect x="380" y="1080" width="420" height="250" rx="6" fill="#0d1020"/>'
    acc = over(acc, svg_rgba(bb))
    bbl = ('<rect x="380" y="1080" width="420" height="250" rx="6" fill="none" stroke="#00e5ff" stroke-width="5"/>'
           + null_mark_svg(590, 1205, 70, 9, "#00e5ff"))
    acc = neon(acc, svg_rgba(bbl), core=0.9)
    # haze over the city
    yy = np.arange(H, dtype=np.float32)[:, None, None]
    acc += np.exp(-((yy - 1750) / 260) ** 2) * np.array([0.10, 0.04, 0.12], np.float32)
    acc = rain(acc, rnd)

    # ledge in the foreground
    ledge = f'<path d="M1650 1720 L{W} 1690 L{W} {H} L1650 {H} Z" fill="#06060a"/>'
    acc = over(acc, svg_rgba(ledge))
    acc = neon(acc, svg_rgba(f'<line x1="1650" y1="1720" x2="{W}" y2="1690" stroke="#00e5ff" stroke-width="4"/>'),
               core=0.8, halos=((4, 0.6), (20, 0.35)))

    # --- the girl, back view, sitting on the ledge ---
    body = ("M2615 1150 C2560 1160 2500 1180 2470 1230 C2445 1275 2440 1330 2445 1400 "
            "C2450 1500 2462 1600 2468 1712 L2932 1705 C2938 1600 2950 1500 2955 1400 "
            "C2960 1330 2955 1275 2930 1230 C2900 1180 2840 1160 2785 1150 Z")
    arms = ("M2500 1250 C2480 1350 2485 1500 2500 1650 M2900 1250 C2920 1350 2915 1500 2900 1650")
    hood = "M2600 1135 C2620 1205 2780 1205 2800 1135 C2760 1110 2640 1110 2600 1135 Z"
    hair = ("M2575 1000 C2570 845 2830 845 2825 1000 C2845 1150 2870 1350 2845 1520 "
            "L2810 1470 L2785 1550 L2750 1478 L2715 1560 L2680 1482 L2645 1548 L2612 1470 L2578 1530 L2560 1465 "
            "C2530 1330 2552 1150 2575 1000 Z")
    strands = ("M2840 1430 C2880 1470 2905 1500 2930 1560 M2565 1420 C2530 1470 2510 1500 2490 1550 "
               "M2700 900 C2690 1100 2700 1300 2715 1540 M2640 930 C2615 1100 2615 1300 2645 1530 "
               "M2760 930 C2785 1100 2790 1300 2785 1530")
    cups = ('<rect x="2548" y="965" width="46" height="96" rx="20"/>'
            '<rect x="2806" y="965" width="46" height="96" rx="20"/>')
    band = "M2575 1000 C2575 840 2825 840 2825 1000"
    ears = "M2600 905 L2618 820 L2668 880 Z M2800 905 L2782 820 L2732 880 Z"
    rim = ('<linearGradient id="rim" x1="2440" y1="0" x2="2960" y2="0" gradientUnits="userSpaceOnUse">'
           '<stop offset="0" stop-color="#00e5ff"/><stop offset="0.45" stop-color="#00e5ff" stop-opacity="0"/>'
           '<stop offset="0.6" stop-color="#ff2e88" stop-opacity="0"/><stop offset="1" stop-color="#ff2e88"/>'
           '</linearGradient>')
    sil = (f'<path d="{body}" fill="{INK}"/><path d="{hood}" fill="#0c0d16" stroke="#1d2233" stroke-width="4"/>'
           f'<path d="{arms}" fill="none" stroke="#1d2233" stroke-width="6" stroke-linecap="round"/>'
           f'<path d="{ears}" fill="{INK}"/>'
           f'<path d="{hair}" fill="#0a0a12"/>'
           f'<path d="{strands}" fill="none" stroke="#1c2233" stroke-width="5" stroke-linecap="round"/>'
           f'<path d="{band}" fill="none" stroke="#2a3148" stroke-width="16" stroke-linecap="round"/>'
           f'<g fill="#1a1f30">{cups}</g>')
    acc = over(acc, svg_rgba(sil))
    lit = (f'<path d="{body}" fill="none" stroke="url(#rim)" stroke-width="5"/>'
           f'<path d="{hair}" fill="none" stroke="url(#rim)" stroke-width="5"/>'
           f'<path d="{ears}" fill="none" stroke="url(#rim)" stroke-width="4"/>'
           '<path d="M2610 890 L2620 850 L2645 878 Z M2790 890 L2780 850 L2755 878 Z" fill="#ff2e88"/>'
           '<rect x="2556" y="990" width="8" height="46" rx="4" fill="#00e5ff"/>'
           '<rect x="2836" y="990" width="8" height="46" rx="4" fill="#00e5ff"/>'
           + null_mark_svg(2700, 1635, 34, 6, "#00e5ff"))
    acc = neon(acc, svg_rgba(lit, rim), core=1.0, halos=((4, 0.7), (16, 0.45), (60, 0.25)))
    finish(acc, "focus-anime-01-night-shift", vignette=0.4)


# ---------------- Option 2: Signal ----------------
def signal():
    rnd = random.Random(5)
    acc = base(center=(16, 18, 30), cx=0.62, cy=0.5)
    # dim glyph rain in the background
    font = ImageFont.truetype(VT, 40)
    g = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(g)
    chars = "0123456789ABCDEF//<>{}#"
    for cx in range(0, W, 30):
        for cy in range(0, H, 38):
            if rnd.random() < 0.35:
                d.text((cx, cy), rnd.choice(chars), font=font, fill=MW.scale(STEEL, 0.4 + rnd.random() * 0.5))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    fade = np.clip(1 - np.exp(-((xx - 2650) / 700) ** 2 - ((yy - 1000) / 900) ** 2) * 0.9, 0, 1)[..., None]
    acc += np.asarray(g, np.float32) / 255 * fade

    # HUD panel in front of her (screen light source)
    hud = ('<rect x="1150" y="640" width="900" height="560" rx="10" fill="#00e5ff" fill-opacity="0.04"/>')
    acc = over(acc, svg_rgba(hud))
    hudl = ('<rect x="1150" y="640" width="900" height="560" rx="10" fill="none" stroke="#00e5ff" stroke-width="4"/>'
            '<line x1="1150" y1="720" x2="2050" y2="720" stroke="#00e5ff" stroke-width="2"/>'
            '<rect x="1200" y="1000" width="40" height="150" fill="#00e5ff"/><rect x="1260" y="1060" width="40" height="90" fill="#00e5ff"/>'
            '<rect x="1320" y="960" width="40" height="190" fill="#00e5ff"/><rect x="1380" y="1030" width="40" height="120" fill="#ff2e88"/>'
            '<rect x="1440" y="980" width="40" height="170" fill="#00e5ff"/>'
            '<polyline points="1560,1120 1640,1040 1720,1080 1800,960 1880,1010 1990,900" fill="none" stroke="#00e5ff" stroke-width="4"/>'
            '<circle cx="1990" cy="900" r="9" fill="#3dff7a"/>'
            + null_mark_svg(1980, 680, 24, 4, "#00e5ff"))
    acc = neon(acc, svg_rgba(hudl), core=0.85, halos=((4, 0.6), (18, 0.35), (70, 0.2)))
    t = Image.new("RGB", (W, H))
    td = ImageDraw.Draw(t)
    f2 = ImageFont.truetype(VT, 52)
    td.text((1190, 655), "NODE_GRID // LINK", font=f2, fill=CYAN)
    for i, line in enumerate(["> handshake ........ OK", "> tunnel ........... UP", "> packets lost ..... 0",
                              "> status: on the grid"]):
        td.text((1200, 760 + i * 52), line, font=f2, fill=MW.scale(CYAN, 0.75))
    acc = glow(acc, t, core=0.9, halos=((4, 0.4), (16, 0.2)))
    # screen light washing over her face
    acc += np.exp(-(((xx - 2250) / 420) ** 2 + ((yy - 900) / 420) ** 2))[..., None] * np.array([0, 0.05, 0.07], np.float32)

    # --- the girl, side profile facing left ---
    hair_back = ("M2560 500 C2760 470 2950 600 2975 830 C3000 1060 3010 1300 3075 1560 "
                 "L2995 1505 L2975 1615 L2905 1525 L2865 1640 L2805 1500 C2770 1360 2730 1210 2690 1110 Z")
    hood = ("M2560 1300 C2700 1250 2900 1300 3060 1450 C3250 1620 3350 1900 3400 2160 L2200 2160 "
            "C2230 1900 2330 1600 2450 1460 C2490 1410 2530 1370 2560 1300 Z")
    face = ("M2560 520 C2420 520 2345 600 2335 720 C2330 785 2338 815 2322 850 "
            "C2305 885 2285 925 2262 968 L2260 978 C2275 990 2292 995 2302 1000 "
            "C2296 1015 2293 1030 2302 1040 C2296 1050 2296 1060 2304 1068 "
            "C2312 1100 2332 1132 2372 1150 C2412 1168 2462 1168 2500 1150 "
            "C2525 1200 2540 1260 2545 1340 L2700 1340 C2690 1250 2690 1150 2700 1080 "
            "C2720 900 2700 700 2560 520 Z")
    bangs = ("M2560 500 C2440 505 2360 580 2338 690 L2372 760 L2380 680 L2420 800 L2440 690 L2485 820 "
             "C2500 760 2505 700 2530 660 C2560 760 2600 900 2610 1020 L2650 960 L2660 1060 "
             "C2700 900 2720 700 2560 500 Z")
    lock = "M2470 940 C2455 1020 2450 1090 2470 1170 L2440 1120 L2430 1180 C2415 1080 2425 990 2470 940 Z"
    cup = '<ellipse cx="2650" cy="905" rx="88" ry="108"/>'
    band = "M2650 800 C2640 640 2600 540 2520 470"
    rim = ('<linearGradient id="rim" x1="2250" y1="0" x2="3080" y2="0" gradientUnits="userSpaceOnUse">'
           '<stop offset="0" stop-color="#00e5ff"/><stop offset="0.35" stop-color="#00e5ff" stop-opacity="0"/>'
           '<stop offset="0.7" stop-color="#ff2e88" stop-opacity="0"/><stop offset="1" stop-color="#ff2e88"/>'
           '</linearGradient>')
    sil = (f'<path d="{hair_back}" fill="#0a0a12"/>'
           f'<path d="{hood}" fill="{INK}"/>'
           '<path d="M2620 1420 C2600 1600 2610 1800 2640 2000" fill="none" stroke="#1d2233" stroke-width="7"/>'
           '<path d="M2760 1400 C2770 1560 2770 1700 2750 1860" fill="none" stroke="#1d2233" stroke-width="7"/>'
           f'<path d="{face}" fill="#0d0e18"/>'
           f'<path d="{bangs}" fill="#0a0a12"/><path d="{lock}" fill="#0a0a12"/>'
           f'<path d="{band}" fill="none" stroke="#2a3148" stroke-width="22" stroke-linecap="round"/>'
           f'<g fill="#1a1f30">{cup}</g>'
           # brow and lashes
           '<path d="M2338 792 Q2368 778 2402 790" fill="none" stroke="#2a3148" stroke-width="6" stroke-linecap="round"/>')
    acc = over(acc, svg_rgba(sil))
    hair_rim = svg_rgba(f'<path d="{hair_back}" fill="none" stroke="url(#rim)" stroke-width="5"/>', rim)
    hood_a = svg_rgba(f'<path d="{hood}" fill="#fff"/><path d="{face}" fill="#fff"/>')[..., 3:4]
    hair_rim[..., 3:4] *= (1 - hood_a)
    acc = neon(acc, hair_rim, core=1.0, halos=((4, 0.7), (16, 0.45), (60, 0.25)))
    lit = (f'<path d="{face}" fill="none" stroke="url(#rim)" stroke-width="5"/>'
           f'<path d="{hood}" fill="none" stroke="url(#rim)" stroke-width="5"/>'
           f'<path d="{bangs}" fill="none" stroke="url(#rim)" stroke-width="4"/>'
           '<path d="M2332 838 Q2366 818 2404 836" fill="none" stroke="#eaf2ff" stroke-width="9" stroke-linecap="round"/>'
           '<path d="M2398 834 L2414 824" stroke="#eaf2ff" stroke-width="6" stroke-linecap="round"/>'
           '<ellipse cx="2352" cy="862" rx="10" ry="19" fill="#00e5ff"/>'
           '<circle cx="2348" cy="852" r="4" fill="#ffffff"/>'
           '<ellipse cx="2650" cy="905" rx="88" ry="108" fill="none" stroke="#00e5ff" stroke-width="6"/>'
           + null_mark_svg(2650, 905, 34, 6, "#ff2e88")
           + '<circle cx="2560" cy="1075" r="7" fill="#3dff7a"/>')
    acc = neon(acc, svg_rgba(lit, rim), core=1.0, halos=((4, 0.7), (16, 0.45), (60, 0.25)))
    finish(acc, "focus-anime-02-signal", scan=True, vignette=0.4)


if __name__ == "__main__":
    for n in sys.argv[2:] or ["nightshift", "signal"]:
        globals()[n]()
