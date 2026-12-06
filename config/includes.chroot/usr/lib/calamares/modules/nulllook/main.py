#!/usr/bin/env python3
# Null OS installer: apply the Look step.
# Reads packagechooser_lookmode / packagechooser_lookicons, downloads the
# matching wallpaper and icon packs into the new system with null-look-pkg
# (GitHub Releases, SHA256-checked) and writes the new user's look.conf.
# The first login applies it (null-look apply --first-login). Never fails the
# install: offline, the user keeps the built-in Null OS wallpaper and icons and
# can download the packs later in Null OS Settings.
import os

import libcalamares
from libcalamares.utils import target_env_call, warning

MODES = ("focus", "fun", "whiteout")
ICONS = ("follow", "focus", "fun", "whiteout", "original")


def pretty_name():
    return "Downloading your wallpapers and icons"


def picked(key, allowed, default):
    v = libcalamares.globalstorage.value(key)
    if isinstance(v, (list, tuple)):
        v = v[0] if v else ""
    v = (v or "").split(",")[0].strip()
    return v if v in allowed else default


def run():
    try:
        gs = libcalamares.globalstorage
        mode_pick = picked("packagechooser_lookmode", MODES + ("focus-anime",), "focus")
        icons = picked("packagechooser_lookicons", ICONS, "follow")
        mode = "focus" if mode_pick == "focus-anime" else mode_pick

        pkgs = [f"null-wallpapers-{mode}"]
        if mode_pick == "focus-anime":
            pkgs.append("null-wallpapers-anime")
        icon_mode = mode if icons == "follow" else icons
        if icon_mode in MODES:
            pkgs.append(f"null-icons-{icon_mode}")

        if target_env_call(["/usr/lib/null-os/null-look-pkg", "install", *pkgs]) != 0:
            warning(f"nulllook: could not download {' '.join(pkgs)}; Settings can retry")

        user = gs.value("username")
        root = gs.value("rootMountPoint")
        if user and root:
            conf_dir = os.path.join(root, "home", user, ".config", "null-os")
            os.makedirs(conf_dir, exist_ok=True)
            with open(os.path.join(conf_dir, "look.conf"), "w") as f:
                f.write(f"[look]\nmode = {mode}\nicons = {icons}\n")
            target_env_call(["chown", "-R", f"{user}:", f"/home/{user}/.config/null-os"])
    except Exception as e:
        warning(f"nulllook: {e}")
    return None
