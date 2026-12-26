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

# Helium is not to be themed. Omarchy writes its browser colour as a policy in
# Chromium's folder, which Helium also reads. Omarchy skips the folder once it
# is gone, so this needs sudo once. Other policies in there are left alone.
policy=/etc/chromium/policies/managed
if command -v helium-browser helium >/dev/null && [[ -d $policy ]]; then
  if [[ -z $(find "$policy" -mindepth 1 ! -name color.json -print -quit) ]]; then
    echo "Removing Omarchy's Chromium theme policy so Helium stays unthemed (sudo)"
    sudo rm -f "$policy/color.json"
    sudo rmdir "$policy"
  else
    echo "Warning: $policy has other policies, so Helium may still be themed" >&2
  fi
fi

omarchy theme set omasidius
