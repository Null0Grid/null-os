#!/usr/bin/env python3
"""Null OS app icon themes — one original glyph per app, three modes.

  NullLine-Focus    : white line glyphs, no tile (dark Neon Lab desktop)
  NullLine-Fun      : baby-blue + pink glyph on a white tile with a pastel rim
  NullLine-Whiteout : black line glyphs, no tile (black-and-white only)

Glyphs are original symbols for what each app does, not redrawn brand logos.
Output: freedesktop icon themes (scalable/apps/*.svg + index.theme) and a preview.
"""
import sys
from pathlib import Path

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "themes")

# Each glyph: list of (role, svg-element) on a 64x64 grid. role M = main, A = accent.
# Elements use {s} for stroke attrs; fills use {fM}/{fA}.
G = {}
G["terminal"] = [
    ("M", '<rect x="9" y="13" width="46" height="38" rx="6"/>'),
    ("A", '<polyline points="18,26 25,32 18,38"/>'),
    ("M", '<line x1="29" y1="40" x2="42" y2="40"/>'),
]
G["null-grid"] = [
    ("M", '<circle cx="32" cy="32" r="15"/>'),
    ("A", '<line x1="21.5" y1="50" x2="35.5" y2="14"/>'),
    ("A", '<line x1="28.5" y1="50" x2="42.5" y2="14"/>'),
]
G["null-file"] = [
    ("M", '<path d="M9 18 h15 l5 5 h26 v26 a3 3 0 0 1 -3 3 h-40 a3 3 0 0 1 -3 -3 z"/>'),
    ("A", '<line x1="9" y1="30" x2="55" y2="30"/>'),
]
G["code"] = [
    ("M", '<polyline points="22,20 11,32 22,44"/>'),
    ("M", '<polyline points="42,20 53,32 42,44"/>'),
    ("A", '<line x1="36" y1="16" x2="28" y2="48"/>'),
]
G["ai-chat"] = [  # Claude launcher: chat bubble + spark
    ("M", '<path d="M12 16 h40 a4 4 0 0 1 4 4 v20 a4 4 0 0 1 -4 4 h-22 l-10 8 v-8 h-8 a4 4 0 0 1 -4 -4 v-20 a4 4 0 0 1 4 -4 z"/>'),
    ("A", '<path d="M32 22 q1.5 6 7 8 q-5.5 2 -7 8 q-1.5 -6 -7 -8 q5.5 -2 7 -8 z"/>'),
]
G["ai-nodes"] = [  # other AI apps: small neural graph
    ("M", '<line x1="16" y1="18" x2="32" y2="32"/><line x1="48" y1="18" x2="32" y2="32"/>'
          '<line x1="16" y1="46" x2="32" y2="32"/><line x1="48" y1="46" x2="32" y2="32"/>'),
    ("M", '<circle cx="16" cy="18" r="5"/><circle cx="48" cy="18" r="5"/>'
          '<circle cx="16" cy="46" r="5"/><circle cx="48" cy="46" r="5"/>'),
    ("A", '<circle cx="32" cy="32" r="6"/>'),
]
G["globe"] = [  # Chrome
    ("M", '<circle cx="32" cy="32" r="21"/>'),
    ("M", '<ellipse cx="32" cy="32" rx="9" ry="21"/>'),
    ("M", '<line x1="14" y1="23" x2="50" y2="23"/><line x1="14" y1="41" x2="50" y2="41"/>'),
    ("A", '<line x1="11" y1="32" x2="53" y2="32"/>'),
]
G["shield"] = [  # Brave
    ("M", '<path d="M32 10 l19 7 v13 c0 12 -8 20 -19 24 c-11 -4 -19 -12 -19 -24 v-13 z"/>'),
    ("A", '<polyline points="23,32 30,39 42,26"/>'),
]
G["enso"] = [  # Zen
    ("M", '<path d="M44 16 A19 19 0 1 0 50 34"/>'),
    ("A", '<circle cx="32" cy="32" r="3.5" class="fillA"/>'),
]
G["layers"] = [  # Tor
    ("M", '<path d="M32 11 A21 21 0 1 1 31.9 11"/>'),
    ("M", '<path d="M32 18 A14 14 0 1 1 31.9 18"/>'),
    ("A", '<circle cx="32" cy="32" r="6"/>'),
]
G["gamepad"] = [  # Steam
    ("M", '<path d="M18 20 h28 c7 0 10 6 11 14 l1 8 c1 6 -6 9 -10 4 l-5 -6 h-22 l-5 6 c-4 5 -11 2 -10 -4 l1 -8 c1 -8 4 -14 11 -14 z"/>'),
    ("A", '<line x1="20" y1="25" x2="20" y2="35"/><line x1="15" y1="30" x2="25" y2="30"/>'),
    ("A", '<circle cx="43" cy="27" r="1.8" class="fillA"/><circle cx="47" cy="33" r="1.8" class="fillA"/>'),
]
G["container"] = [  # Docker
    ("M", '<rect x="9" y="20" width="46" height="26" rx="2"/>'),
    ("M", '<line x1="18" y1="25" x2="18" y2="41"/><line x1="25" y1="25" x2="25" y2="41"/>'
          '<line x1="32" y1="25" x2="32" y2="41"/><line x1="39" y1="25" x2="39" y2="41"/>'
          '<line x1="46" y1="25" x2="46" y2="41"/>'),
    ("A", '<line x1="14" y1="52" x2="50" y2="52"/>'),
]
G["remote"] = [  # Remmina / RDP
    ("M", '<rect x="9" y="12" width="46" height="31" rx="4"/>'),
    ("M", '<line x1="32" y1="43" x2="32" y2="51"/><line x1="22" y1="52" x2="42" y2="52"/>'),
    ("A", '<line x1="20" y1="28" x2="42" y2="28"/><polyline points="35,21 42,28 35,35"/>'),
]
G["vault"] = [  # Obsidian: notebook with linked notes
    ("M", '<rect x="13" y="9" width="38" height="46" rx="4"/>'),
    ("M", '<line x1="20" y1="9" x2="20" y2="55"/>'),
    ("A", '<line x1="30" y1="24" x2="42" y2="30"/><line x1="42" y1="30" x2="32" y2="42"/>'),
    ("A", '<circle cx="30" cy="24" r="3"/><circle cx="42" cy="30" r="3"/><circle cx="32" cy="42" r="3"/>'),
]
G["pen-nib"] = [  # Adobe family (web launcher)
    ("M", '<path d="M32 9 l14 20 l-14 26 l-14 -26 z"/>'),
    ("M", '<line x1="32" y1="31" x2="32" y2="55"/>'),
    ("A", '<circle cx="32" cy="31" r="4"/>'),
]
G["doc"] = [  # Writer
    ("M", '<path d="M15 9 h24 l10 10 v36 h-34 z"/><polyline points="39,9 39,19 49,19"/>'),
    ("A", '<line x1="21" y1="29" x2="43" y2="29"/><line x1="21" y1="36" x2="43" y2="36"/><line x1="21" y1="43" x2="35" y2="43"/>'),
]
G["sheet"] = [  # Calc
    ("M", '<path d="M15 9 h24 l10 10 v36 h-34 z"/><polyline points="39,9 39,19 49,19"/>'),
    ("A", '<rect x="21" y="27" width="22" height="20"/><line x1="21" y1="34" x2="43" y2="34"/>'
          '<line x1="21" y1="41" x2="43" y2="41"/><line x1="30" y1="27" x2="30" y2="47"/>'),
]
G["slides"] = [  # Impress
    ("M", '<rect x="9" y="12" width="46" height="30" rx="3"/>'),
    ("M", '<line x1="32" y1="42" x2="24" y2="54"/><line x1="32" y1="42" x2="40" y2="54"/>'),
    ("A", '<line x1="20" y1="34" x2="20" y2="29"/><line x1="28" y1="34" x2="28" y2="23"/>'
          '<line x1="36" y1="34" x2="36" y2="26"/><line x1="44" y1="34" x2="44" y2="20"/>'),
]
G["office"] = [  # LibreOffice start center
    ("M", '<path d="M15 9 h24 l10 10 v36 h-34 z"/><polyline points="39,9 39,19 49,19"/>'),
    ("A", '<circle cx="32" cy="36" r="8"/>'),
]
G["mail"] = [  # Proton Mail
    ("M", '<rect x="9" y="15" width="46" height="34" rx="4"/>'),
    ("A", '<polyline points="11,18 32,35 53,18"/>'),
]
G["tunnel"] = [  # Proton VPN: lock
    ("M", '<rect x="15" y="29" width="34" height="25" rx="4"/>'),
    ("M", '<path d="M22 29 v-7 a10 10 0 0 1 20 0 v7"/>'),
    ("A", '<circle cx="32" cy="40" r="3"/><line x1="32" y1="43" x2="32" y2="48"/>'),
]
G["key"] = [  # Proton Pass
    ("M", '<circle cx="22" cy="32" r="11"/>'),
    ("M", '<line x1="33" y1="32" x2="54" y2="32"/>'),
    ("A", '<line x1="46" y1="32" x2="46" y2="40"/><line x1="52" y1="32" x2="52" y2="38"/>'),
    ("A", '<circle cx="22" cy="32" r="3.5"/>'),
]
G["cloud"] = [  # Proton Drive
    ("M", '<path d="M19 46 a10 10 0 0 1 -1 -20 a14 14 0 0 1 27 -3 a11 11 0 0 1 1 23 z"/>'),
    ("A", '<line x1="32" y1="42" x2="32" y2="29"/><polyline points="26,34 32,28 38,34"/>'),
]
G["reel"] = [  # DaVinci Resolve
    ("M", '<circle cx="32" cy="32" r="21"/>'),
    ("M", '<circle cx="32" cy="19" r="5"/><circle cx="44.4" cy="28" r="5"/><circle cx="39.6" cy="42.5" r="5"/>'
          '<circle cx="24.4" cy="42.5" r="5"/><circle cx="19.6" cy="28" r="5"/>'),
    ("A", '<circle cx="32" cy="32" r="2.5" class="fillA"/>'),
]
G["photo"] = [  # GIMP
    ("M", '<rect x="9" y="13" width="46" height="38" rx="4"/>'),
    ("M", '<polyline points="12,47 26,31 36,41 42,35 52,46"/>'),
    ("A", '<circle cx="42" cy="23" r="4.5"/>'),
]
G["bezier"] = [  # Inkscape
    ("M", '<path d="M12 46 C 24 8, 40 56, 52 18"/>'),
    ("A", '<line x1="12" y1="46" x2="19" y2="28"/><line x1="52" y1="18" x2="45" y2="36"/>'),
    ("A", '<rect x="16" y="25" width="6" height="6"/><rect x="42" y="33" width="6" height="6"/>'),
]
G["brush"] = [  # Krita
    ("M", '<line x1="50" y1="10" x2="30" y2="34"/>'),
    ("M", '<path d="M30 34 l6 5 c-3 8 -10 12 -22 14 c3 -10 7 -17 16 -19 z"/>'),
    ("A", '<path d="M10 56 c8 -1 14 1 20 -1"/>'),
]

# glyph -> icon names it is installed under (native .deb/.desktop names + Flatpak IDs).
NAMES = {
    "terminal": ["utilities-terminal", "org.kde.konsole", "konsole"],
    "null-grid": ["null-grid", "node-grid"],
    "null-file": ["null-file", "system-file-manager"],
    "code": ["vscode", "code", "com.visualstudio.code"],
    "ai-chat": ["claude", "null-claude"],
    "ai-nodes": ["null-ai", "chatgpt", "gemini", "ollama"],
    "globe": ["google-chrome", "com.google.Chrome"],
    "shield": ["brave-browser", "com.brave.Browser"],
    "enso": ["zen-browser", "zen", "app.zen_browser.zen"],
    "layers": ["torbrowser", "torbrowser-launcher", "org.torproject.torbrowser-launcher"],
    "gamepad": ["steam", "com.valvesoftware.Steam"],
    "container": ["docker-desktop", "docker"],
    "remote": ["org.remmina.Remmina", "remmina"],
    "vault": ["obsidian", "md.obsidian.Obsidian"],
    "pen-nib": ["null-adobe-web", "adobe"],
    "doc": ["libreoffice-writer", "org.libreoffice.LibreOffice.writer"],
    "sheet": ["libreoffice-calc", "org.libreoffice.LibreOffice.calc"],
    "slides": ["libreoffice-impress", "org.libreoffice.LibreOffice.impress"],
    "office": ["libreoffice-startcenter", "org.libreoffice.LibreOffice"],
    "mail": ["proton-mail", "me.proton.Mail"],
    "tunnel": ["proton-vpn", "protonvpn-app", "com.protonvpn.www"],
    "key": ["proton-pass", "me.proton.Pass"],
    "cloud": ["proton-drive", "me.proton.Drive"],
    "reel": ["davinci-resolve", "DV_Resolve", "com.blackmagicdesign.resolve"],
    "photo": ["gimp", "org.gimp.GIMP"],
    "bezier": ["inkscape", "org.inkscape.Inkscape"],
    "brush": ["krita", "org.kde.krita"],
}
LABELS = {
    "terminal": "Terminal", "null-grid": "Null Grid", "null-file": "Null File", "code": "VS Code",
    "ai-chat": "Claude", "ai-nodes": "Other AIs", "globe": "Chrome", "shield": "Brave", "enso": "Zen",
    "layers": "Tor", "gamepad": "Steam", "container": "Docker", "remote": "RDP (Remmina)",
    "vault": "Obsidian", "pen-nib": "Adobe (web)", "doc": "Writer", "sheet": "Calc", "slides": "Impress",
    "office": "LibreOffice", "mail": "Proton Mail", "tunnel": "Proton VPN", "key": "Proton Pass",
    "cloud": "Proton Drive", "reel": "DaVinci Resolve", "photo": "GIMP", "bezier": "Inkscape", "brush": "Krita",
}

MODES = {
    "Focus": dict(M="#ffffff", A="#ffffff", tile=None, desc="Null OS Focus Mode (dark, Neon Lab)"),
    "Fun": dict(M="#3f95d6", A="#ff6fae", tile="fun", desc="Null OS Fun Mode (baby blue, pink, white)"),
    "Whiteout": dict(M="#000000", A="#000000", tile=None, desc="Null OS Whiteout Mode (black and white)"),
}


def svg(glyph, mode):
    p = MODES[mode]
    sw = 3.6 if p["tile"] else 3.8
    parts = []
    if p["tile"] == "fun":
        parts.append(
            '<defs><linearGradient id="rim" x1="0" y1="0" x2="1" y2="1">'
            '<stop offset="0" stop-color="#89cff0"/><stop offset="1" stop-color="#ffaacd"/></linearGradient></defs>'
            '<rect x="2" y="2" width="60" height="60" rx="15" fill="url(#rim)"/>'
            '<rect x="4.5" y="4.5" width="55" height="55" rx="12.5" fill="#ffffff"/>'
        )
        # glyph drawn at 80% inside the tile
        parts.append('<g transform="translate(32 32) scale(0.74) translate(-32 -32)">')
    for role, el in G[glyph]:
        col = p[role]
        el = el.replace('class="fillA"', f'fill="{p["A"]}" stroke="none"')
        parts.append(f'<g fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="round" '
                     f'stroke-linejoin="round">{el}</g>')
    if p["tile"]:
        parts.append("</g>")
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">'
            + "".join(parts) + "</svg>\n")


def index_theme(mode):
    return f"""[Icon Theme]
Name=NullLine {mode}
Comment={MODES[mode]['desc']}
Inherits={'NullLine,breeze-dark' if mode == 'Focus' else 'breeze'},hicolor
Directories=scalable/apps

[scalable/apps]
Size=64
MinSize=16
MaxSize=512
Type=Scalable
Context=Applications
"""


def main():
    for mode in MODES:
        d = OUT / f"NullLine-{mode}" / "scalable" / "apps"
        d.mkdir(parents=True, exist_ok=True)
        for glyph, names in NAMES.items():
            s = svg(glyph, mode)
            for n in names:
                (d / f"{n}.svg").write_text(s)
        (OUT / f"NullLine-{mode}" / "index.theme").write_text(index_theme(mode))
    print("themes written to", OUT)


if __name__ == "__main__":
    main()
