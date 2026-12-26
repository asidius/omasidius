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

omarchy theme set omasidius
