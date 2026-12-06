# Null OS — Design

The decisions behind Null OS 1.2.1. Change this file first, then the build.

## Identity

| | |
|---|---|
| Name | **Null OS**, part of the Null Grid family |
| Base | Debian 13 "trixie" (stable), stock Debian kernel |
| Target | Daily-driver desktop that runs well from a USB stick (live + persistence), installable to disk |
| Look | **Neon Lab**: near-black `#0a0a0f`, cyan `#00e5ff` primary neon, pink `#ff2e88` secondary, lab green `#3dff7a`, amber/red for alerts only |
| Neon rule | Neon only where it means something. Everything is quiet white or grey at rest; cyan marks what's live, hovered or selected |
| Theme | Dark only (no light mode), like the other Null Grid apps |

## Display modes

| Mode | Status | Wallpapers | Icons |
|---|---|---|---|
| **Focus** | Default | Grid Horizon, Circuit, Hex Mesh, Signal Rain, Contour, Glitch Mark (+ optional Anime pack: Night Shift, Signal) | **NullLine Focus** (white lines; falls back to NullLine, then Breeze Dark) |
| **Fun** | Experiment | Pastel Horizon, Cotton Candy, Hex Pop, Sprinkles, Pastel Contour, Glitch Pop | **NullLine Fun** (blue/pink on white tiles) |
| **Whiteout** | Next step | Mono Horizon, Halftone, Mono Hex, Ink Sprinkles, Mono Contour, Glitch Ink | **NullLine Whiteout** (black lines) |

The art is **not on the ISO**. It lives in [Null0Grid/null-os-art](https://github.com/Null0Grid/null-os-art)
as 7 Debian packages (`null-wallpapers-focus|anime|fun|whiteout`, `null-icons-focus|fun|whiteout`)
published as GitHub Releases with a `null-art.json` list of SHA256 checksums.

- **Installer Look step** (two pages: mode, then icons) records the choice; the `nulllook` job
  downloads the packs into the new system after the packages step. Offline installs keep the
  built-in Null OS wallpaper and NullLine icons; the first login says how to download later.
- **Null OS Settings** (`null-settings`): display mode, wallpaper, icon theme (follow mode /
  NullLine Focus / Fun / Whiteout / Original = Breeze), add or remove any pack, desktop shortcuts.
- **`null-look`** does the work for both (`status`, `list`, `mode`, `icons`, `wallpaper`, `add`,
  `remove`, `apply`); package changes go through `pkexec /usr/lib/null-os/null-look-pkg`, which
  only accepts the 7 known packages, downloads over HTTPS and refuses checksum mismatches.
- Choices are per user in `~/.config/null-os/look.conf`.
- Generators: `tools/art/` (see its README).

## The Null mark

A ring crossed by two parallel slashes (echoes the Null Grid `//` family mark).

- Defined once as geometry in `config/includes.chroot/usr/share/null-os/null-mark.py`
- Patched into **Null Mono** (JetBrains Mono) at **U+E900** at build time
- Used in: the shell prompt, wallpaper, login avatar, boot menu, Plymouth startup and shutdown

## Desktop

| Area | Choice |
|---|---|
| Desktop | **KDE Plasma 6** |
| Layout | **Windows style**: bottom taskbar with start menu (Kickoff, Null mark button), tray, clock |
| Window theme | Breeze, with a custom **Null Lab** color scheme (cyan selection and hover) |
| Icons | **NullLine**: BeautyLine (GPL) recolored to pure white line icons; hover and selection glow cyan |
| Fonts | **Silkscreen** for titles (window titles, login, splash), **VT323** for accents, **Inter** for body text, **Null Mono** for terminals and code. Silkscreen and VT323 match the Null Grid browser |
| Login | SDDM with the Null OS background |
| Startup | Plymouth: static burst, RGB split (cyan/pink), tear lines, sliced half-render, mark snaps in, "NULL OS" flickers pink/cyan, cyan loading bar |
| Shutdown | Plymouth: short glitch, then CRT collapse to a white line and a dot. "powering down // see you on the grid" |
| Boot menu (ISO) | Null OS splash instead of the Debian helmet |

## Terminal and shell

| | |
|---|---|
| Terminal | **Konsole** with a Null Lab color scheme and Null Mono; **fastfetch** with the Null mark logo and a Base line showing Debian |
| Shell | **zsh** for every user, autosuggestions and syntax highlighting |
| Prompt | Kali-style two lines: `┌──(user<mark>host)-[path]-[branch]-[✗ code]` / `└─$` |
| Fallback | `@` instead of the mark over SSH or on the text console |
| Root | Frame turns red, prompt char `#` |

## Apps

| Role | App |
|---|---|
| Web browser | **Null Grid**, latest `.deb` from Null0Grid/null-grid releases; Null Search default |
| App store | **Discover** with Flathub enabled |
| File manager | **Null File** (Null Grid app, Tauri), latest `.deb` from Null0Grid/null-file releases; default for folders; updates through its signed apt repo |
| Gamer Mode | **NULL // PLAY**, not on the ISO; part of **Full** (latest .deb from Null0Grid/null-play releases). Its package brings its own entry points |
| Code editor | **VSCodium** (VS Code without Microsoft branding or telemetry; bundling Microsoft's build isn't allowed by its license) |
| Office | Not preinstalled (keeps the ISO under 2 GB); part of **Full** |
| Media | **VLC** |
| Images / PDF | Gwenview, Okular |
| Network toolkit | nmap, tcpdump, Wireshark, iperf3, mtr, dnsutils, lldpd, ethtool, nftables, wireguard-tools, arp-scan, ipcalc, snmp, minicom, picocom, Remmina |
| Containers | Not preinstalled; part of **Full** (Docker, Compose, Podman) |
| Minimal / Full | Like Ubuntu. **Minimal** (the default) is the Null OS desktop only: Plasma, Konsole, Null Grid, Null File, Ark, Spectacle, the zsh prompt and fastfetch. **Full** is ticked on the installer's **Apps** page (Calamares netinstall, downloads during install so the ISO stays small) or added later with **Null OS Extras** (`null-extras`), also in the live session. Full groups: Desktop apps (VLC, Gwenview, Okular), Discover + Flathub, VSCodium, Remote desktop (Remmina RDP/VNC), Network toolkit (Wireshark, nmap, tcpdump, mtr, iperf3, WireGuard...), Firewall (ufw), Office (LibreOffice), Docker + Podman, QEMU/KVM, VirtualBox 7.2, VS Code, Claude (Claude Desktop + Claude Code), NULL // PLAY, Tactical (Tor Browser, torsocks, proxychains, macchanger, firejail, mat2, BleachBit, OnionShare; OSINT: recon-ng, Sherlock, dnsrecon, dnsenum, fierce, Sublist3r, dnstwist, WhatWeb, wafw00f, exiftool), Homelab (Ansible, kubectl, Terraform), Programming (build tools, Python, Node.js, Go, Rust, Java, gh). One script defines the groups for both |
| Architectures | **x64** (BIOS and UEFI) and **ARM64** (UEFI only: Apple Silicon Macs in UTM/Parallels, ARM servers and cloud VMs). Same system and apps; ARM64 has no VirtualBox (no Linux ARM build) and no Intel/AMD microcode. Built natively on GitHub's ARM64 runners (`ARCH=arm64 ./build.sh`) |
| Null apps | Browser only for now (Notes, Drive, Scribe later) |
| Desktop shortcuts | `null-shortcuts` asks "Add to desktop?" when a new app is installed (apt, Flatpak, Steam games); **Null OS Settings** picks Original or NullLine icons and turns the prompt on or off (Settings also holds display mode, wallpaper, icon theme and art packs) |

## System

| | |
|---|---|
| Installer | **Calamares** (graphical), Null OS branding |
| Firewall | **On**: block incoming except SSH, allow outgoing (ufw, plasma-firewall for the GUI) |
| SSH | Installed, root login disabled |
| Updates | Unattended security upgrades |
| USB | Live persistence (`tools/make-usb.sh` adds the partition) |
| Live session | User `user` / `live`, auto-login straight into Plasma |

## Installer steps

Calamares runs these steps in order. The six new steps were designed on the
"Null OS Installer Steps" canvas (https://claude.ai/artifact/8scwft55PfKmC9vjF82jqM).
Every screen uses the same layout: step list on the left (done = green check,
current = cyan), step number in pink VT323, Silkscreen title, Back / Next.

Welcome → Location → Keyboard → Partitions → Users → **Edition** → **Browser** → **Look** → **Apps** → **Experimental** → **Security** → **Summary** → Install

| Step | What it does |
|---|---|
| Edition | Minimal or Full (the existing netinstall page). Sets what the later steps preselect |
| **Browser** (07) | One flat grid of 28 browsers, each with its real logo, no categories. Null Grid is always installed, locked, and the default. Full preselects Chrome, Brave, Zen, Tor Browser; Minimal preselects nothing else. Browsers with no ARM64 build are greyed out on ARM64 with an "x64" tag. Install step only (not in Null OS Extras) |
| **Look** (08) | Two pages. Mode: Focus (default), Focus + Anime pack, Fun (experiment), Whiteout (coming next), each with a wallpaper preview. Icons: match the mode (default), NullLine Focus, Fun, Whiteout or Original. The picked packs download from Null0Grid/null-os-art during install. All of it can be changed later in Null OS Settings |
| **Apps** (09) | Checklist with the Edition's picks ticked: Code (VS Code, VSCodium), AI (Claude, ChatGPT preview, Ollama), Office and notes (LibreOffice, Obsidian), Creative (GIMP, Inkscape, Krita, DaVinci Resolve x64), Network and tools (Docker + Compose, Remmina, Wireshark, VirtualBox x64), Proton (VPN, Pass, Mail), Media (VLC). No Adobe (no Linux version) |
| **Experimental** (10) | Early Null projects, each its own package and removable: **Null//Short** (arrow-code launcher, on by default) and **NULL // PLAY** (Gamer Mode). Tyler stays hidden here |
| **Security** (11) | Switches for firewall (block incoming except SSH), SSH server (root login stays off) and automatic security updates; optional SSH public key pasted into the user's authorized_keys |
| **Summary** (12) | Packet (happy, BT-0443) beside cards for System, Browsers (logos), Look, Apps, Experimental and Security, each with an Edit link back to its step. Warns that installing erases the chosen disk. "Install Null OS" button |

### Browser list

The browser step and its packages come from one file,
`config/includes.chroot/usr/share/null-os/browsers.yaml`. Logos live next to it
in `browser-logos/` (96 px PNGs, fetched from each project's own repo or an open
icon set at build time by `tools/fetch-browser-logos.sh`, bundled in the ISO so the
step works offline). Third-party apt repos and their keys are added only for
browsers the user ticks; Flatpak browsers turn on Flathub if it is off.

## Status (1.2.1, verified in a VM on every build)

Working: Null OS boot menu, glitch startup animation, live auto-login into
Plasma, Null OS wallpaper / colors / NullLine icons / Silkscreen titles,
Null Grid browser as the default, Konsole two-line prompt with the Null
mark, `@` fallback on the console, red root prompt, "Install Null OS"
launcher, Null OS login screen and logo, `null-info` reports Null OS.

Known issues:
- **Shutdown animation freezes on its first frame during a real shutdown
  in the VM.** Run by hand it plays fully (glitch, CRT collapse), so the
  theme works; the freeze looks like the VM's graphics handoff at power-off.
  Needs a test on real hardware.
- Calamares installer and the firewall's first-boot setup aren't exercised by
  the VM test yet.

## Open

- Optional startup/shutdown sounds
- Null Notes, Drive and Scribe as preinstalled apps
- Fully custom SDDM theme and Calamares slideshow
- [done in 0.2] Start-menu button shows the Null mark
- Own signed apt repo for Null OS packages
