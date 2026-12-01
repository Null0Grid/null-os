#!/usr/bin/env bash
# Refresh the browser logos used by the installer's Browser step.
# Pulls each logo from the browser's own repo or an open icon set, renders it
# to a 96 px PNG, and writes it to usr/share/null-os/browser-logos/.
# Needs: git, rsvg-convert, ImageMagick (convert).
set -euo pipefail

OUT="$(cd "$(dirname "$0")/.." && pwd)/config/includes.chroot/usr/share/null-os/browser-logos"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
mkdir -p "$OUT"

# Shallow, blobless clone; check out only the files asked for.
grab() { # repo dir file...
  local repo=$1 dir=$WORK/$2; shift 2
  [ -d "$dir" ] || git clone -q --depth 1 --filter=blob:none --no-checkout "https://github.com/$repo.git" "$dir"
  git -C "$dir" checkout -q HEAD -- "$@"
}

render() { # source-file name
  case "$1" in
    *.svg) rsvg-convert -w 96 -h 96 -a "$1" -o "$OUT/$2.png" ;;
    *)     convert "$1" -resize 96x96 "$OUT/$2.png" ;;
  esac
  echo "  $2"
}

echo "Browser logo set (alrra/browser-logos)"
BL=src
grab alrra/browser-logos bl \
  $BL/chrome/chrome.svg $BL/chromium/chromium.svg $BL/firefox/firefox.svg \
  $BL/firefox-nightly/firefox-nightly.svg $BL/edge/edge.svg $BL/brave/brave.svg \
  $BL/opera/opera.svg $BL/vivaldi/vivaldi.svg $BL/yandex/yandex.png $BL/tor/tor.png \
  $BL/pale-moon/pale-moon.png $BL/seamonkey/seamonkey.png $BL/falkon/falkon.svg \
  $BL/konqueror/konqueror.png $BL/qutebrowser/qutebrowser.svg $BL/web/web.svg
for p in chrome chromium firefox edge brave opera vivaldi falkon qutebrowser; do render "$WORK/bl/$BL/$p/$p.svg" "$p"; done
render "$WORK/bl/$BL/firefox-nightly/firefox-nightly.svg" firefoxnightly
render "$WORK/bl/$BL/yandex/yandex.png" yandex
render "$WORK/bl/$BL/tor/tor.png" tor
render "$WORK/bl/$BL/pale-moon/pale-moon.png" palemoon
render "$WORK/bl/$BL/seamonkey/seamonkey.png" seamonkey
render "$WORK/bl/$BL/konqueror/konqueror.png" konqueror
render "$WORK/bl/$BL/web/web.svg" gnomeweb

echo "Dashboard icon set (homarr-labs/dashboard-icons)"
grab homarr-labs/dashboard-icons di svg/mullvad-browser.svg svg/librewolf.svg svg/floorp.svg svg/zen-browser.svg
render "$WORK/di/svg/mullvad-browser.svg" mullvad
render "$WORK/di/svg/librewolf.svg" librewolf
render "$WORK/di/svg/floorp.svg" floorp
render "$WORK/di/svg/zen-browser.svg" zen

echo "Project repos"
grab BrowserWorks/Waterfox waterfox waterfox/browser/branding/default256.png
render "$WORK/waterfox/waterfox/browser/branding/default256.png" waterfox
grab imputnet/helium helium resources/branding/product_logo.svg
render "$WORK/helium/resources/branding/product_logo.svg" helium
grab Alex313031/thorium thorium logos/NEW/product_logo_256.png
render "$WORK/thorium/logos/NEW/product_logo_256.png" thorium
grab atlas-engineer/nyxt nyxt assets/icons/nyxt_256x256.png
render "$WORK/nyxt/assets/icons/nyxt_256x256.png" nyxt
grab LadybirdBrowser/ladybird ladybird UI/Icons/macos/app_icon.iconset/icon_128x128.png
render "$WORK/ladybird/UI/Icons/macos/app_icon.iconset/icon_128x128.png" ladybird
grab flathub/io.github.ungoogled_software.ungoogled_chromium ugc branding/logo.svg
render "$WORK/ugc/branding/logo.svg" ungoogled

# nullgrid.png (the Null mark) and lynx.png (terminal glyph; Lynx has no logo)
# are drawn by hand and kept in the repo.
echo "Done: $(ls "$OUT" | wc -l) logos in $OUT"
