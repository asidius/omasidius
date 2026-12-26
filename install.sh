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

omarchy theme set omasidius
