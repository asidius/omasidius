#!/bin/bash
# Installs Omasidius as your own theme (not a git clone), so Omarchy also
# applies hyprland.lua: rounding, blur, shadows, gradient borders.
set -euo pipefail

src=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
dest="$HOME/.config/omarchy/themes/omasidius"

if [[ $src == "$dest" ]]; then
  echo "Run this from a separate clone, not from $dest" >&2
  exit 1
fi

rm -rf "$dest"
mkdir -p "$dest"
cp -r "$src"/{backgrounds,colors.toml,hyprland.lua,shell.toml,btop.theme,keyboard.rgb} "$dest/"
[[ -f $src/preview.png ]] && cp "$src/preview.png" "$dest/"

# fastfetch is not part of Omarchy's theme system, so it goes in your config.
# A config you already had is kept once as config.jsonc.bak.
ff="$HOME/.config/fastfetch"
mkdir -p "$ff"
if [[ -f $ff/config.jsonc && ! -e $ff/config.jsonc.bak ]] && ! grep -q omasidius "$ff/config.jsonc"; then
  cp "$ff/config.jsonc" "$ff/config.jsonc.bak"
fi
cp "$src"/fastfetch/{config.jsonc,omasidius.png} "$ff/"

# Helium is not to be themed. It reads Chromium's policy folder, where Omarchy
# writes the theme colour on every switch. Omarchy skips that folder when it is
# a symlink, while the browser still follows it, so the other policies keep
# working. Needs sudo once.
policy=/etc/chromium/policies/managed
real=/etc/chromium/policies/omarchy-managed
if [[ -d $policy && ! -L $policy ]]; then
  echo "Stopping Omarchy from colouring Helium (sudo)"
  sudo rm -f "$policy/color.json"
  sudo rm -rf "$real"
  sudo mv "$policy" "$real"
  sudo ln -s "$real" "$policy"
fi
sudo rm -f "$real/color.json"

omarchy theme set omasidius

# Matching dock and launcher icons, on a frosted shelf. Run this again after
# installing a new app to give it a tile too.
python3 "$src/icons/build.py"
omarchy icons set omasidius
omarchy dock background glassy
