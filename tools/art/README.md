# tools/art: rebuild the Null OS art

The wallpapers and NullLine icon themes are made by these scripts. The finished
art and its packages live in **[Null0Grid/null-os-art](https://github.com/Null0Grid/null-os-art)**;
Null OS downloads them from that repo's releases (installer Look step, Null OS Settings).

Needs Python 3 with Pillow (`apt install python3-pil`). Fonts are in `fonts/`.

| Script | Makes |
|---|---|
| `make_wallpapers.py OUT [pattern…]` | Focus Mode: horizon, circuit, hexmesh, rain, contour, glitch |
| `make_fun_wallpapers.py OUT [pattern…]` | Fun Mode: horizon, cotton, hexpop, sprinkles, contour, glitch |
| `make_whiteout_wallpapers.py OUT [pattern…]` | Whiteout Mode: horizon, halftone, hexmono, sprinkles, contour, glitch |
| `make_anime.py OUT [nightshift|signal]` | Focus anime pack |
| `make_phone.py OUT` | Phone wallpapers (not part of the OS) |
| `make_icons.py OUT` | NullLine-Focus / Fun / Whiteout icon themes |
| `make_previews.py ART_REPO` | Small JPEG previews for the installer's Look pages (`config/includes.chroot/usr/share/null-os/look/`) |

Wallpapers are 3840x2160; set `VERTICAL=1` for 2160x3840.

## Updating the art

1. Run the script(s) and copy the results into `art/` in a checkout of null-os-art.
2. Run `make_previews.py` against that checkout if the first wallpaper of a mode or the icons changed.
3. In null-os-art, push a tag (`git tag v1.0.1 && git push --tags`). Its release
   workflow builds the 7 packages and publishes them. Installed systems pick
   them up with `sudo /usr/lib/null-os/null-look-pkg upgrade`.
