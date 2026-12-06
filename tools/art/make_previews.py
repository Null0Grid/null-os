#!/usr/bin/env python3
"""Small preview pictures for the installer's Look pages.

    python3 tools/art/make_previews.py /path/to/null-os-art

Reads the full-size art from a checkout of Null0Grid/null-os-art and writes
960x540 JPEGs to config/includes.chroot/usr/share/null-os/look/. The art is only
scaled down; nothing else changes. Needs Pillow and rsvg-convert (librsvg2-bin).
"""
import io
import subprocess
import sys
from pathlib import Path

from PIL import Image

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "config/includes.chroot/usr/share/null-os/look"
W, H = 960, 540

MODES = {
    "mode-focus": "art/focus/16x9/01-grid-horizon.png",
    "mode-focus-anime": "art/focus/anime/focus-anime-01-night-shift.png",
    "mode-fun": "art/fun/16x9/fun-01-pastel-horizon.png",
    "mode-whiteout": "art/whiteout/16x9/whiteout-01-mono-horizon.png",
}
ICON_SAMPLE = ["utilities-terminal", "null-grid", "null-file", "code", "steam", "obsidian",
               "gimp", "krita", "libreoffice-writer", "proton-mail"]
ICON_THEMES = {"icons-focus": ("NullLine-Focus", "#0a0a0f"),
               "icons-fun": ("NullLine-Fun", "#f4f9ff"),
               "icons-whiteout": ("NullLine-Whiteout", "#ffffff")}


def svg(path, size):
    png = subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size), str(path)],
                         check=True, capture_output=True).stdout
    return Image.open(io.BytesIO(png)).convert("RGBA")


def main():
    art = Path(sys.argv[1]) if len(sys.argv) > 1 else sys.exit(__doc__)
    OUT.mkdir(parents=True, exist_ok=True)
    for name, rel in MODES.items():
        im = Image.open(art / rel).convert("RGB").resize((W, H), Image.LANCZOS)
        im.save(OUT / f"{name}.jpg", quality=86, optimize=True)
    for name, (theme, bg) in ICON_THEMES.items():
        sheet = Image.new("RGBA", (W, H), bg)
        size, gap = 120, 48
        cols = 5
        x0 = (W - cols * size - (cols - 1) * gap) // 2
        y0 = (H - 2 * size - gap) // 2
        for i, icon in enumerate(ICON_SAMPLE):
            ic = svg(art / "art/icons" / theme / "scalable/apps" / f"{icon}.svg", size)
            sheet.alpha_composite(ic, (x0 + (i % cols) * (size + gap), y0 + (i // cols) * (size + gap)))
        sheet.convert("RGB").save(OUT / f"{name}.jpg", quality=90, optimize=True)
    print("previews written to", OUT)


if __name__ == "__main__":
    main()
