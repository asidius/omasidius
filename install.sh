#!/bin/bash
# Installs Omasidius as your own theme (not a git clone), so Omarchy also applies hyprland.lua.
set -euo pipefail

src=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
themes="$HOME/.config/omarchy/themes"
dest="$themes/omasidius"

if [[ $src == "$dest" ]]; then
  echo "Run this from a separate clone, not from $dest" >&2
  exit 1
fi

# OWE plays the wallpaper's intro and loop.
command -v owe >/dev/null || omarchy pkg add owe

# The old On Air variant is gone.
rm -rf "$themes/omasidius-on-air" "$HOME/.config/omarchy/icons/omasidius-on-air"
rm -rf "$dest"
mkdir -p "$dest"
cp -r "$src"/{backgrounds,splash,colors.toml,hyprland.lua,shell.toml,btop.theme,keyboard.rgb,preview.png} "$dest/"
cp "$src"/fastfetch/omasidius.{png,gif} "$dest/"

# fastfetch is not part of Omarchy's theme system, so it goes in your config.
# Whatever you had is kept beside it.
ff="$HOME/.config/fastfetch"
mkdir -p "$ff"
if [[ -f $ff/config.jsonc ]] && ! grep -q "O M A S I D I U S" "$ff/config.jsonc"; then
  cp "$ff/config.jsonc" "$ff/config.jsonc.$(date +%Y%m%d-%H%M%S).bak"
fi
cp "$src"/fastfetch/{config.jsonc,omasidius.png,omasidius.gif} "$ff/"
# Kitty can animate the art. Elsewhere the config keeps the still picture.
if command -v kitten >/dev/null; then
  sed -i 's/"type": "auto"/"type": "kitty-icat"/; s/omasidius\.png"/omasidius.gif"/' "$ff/config.jsonc"
fi

# Helium is not to be themed. It reads Chromium's policy folder, where Omarchy
# writes the theme colour on every switch. Omarchy skips that folder when it is
# a symlink, while the browser still follows it. Needs sudo once.
policy=/etc/chromium/policies/managed
real=/etc/chromium/policies/omarchy-managed
if [[ -d $policy && ! -L $policy ]]; then
  echo "Stopping Omarchy from colouring Helium (sudo)"
  sudo rm -f "$policy/color.json"
  sudo rm -rf "$real"
  sudo mv "$policy" "$real"
  sudo ln -s "$real" "$policy"
fi
if [[ -e $real/color.json ]]; then sudo rm -f "$real/color.json"; fi

# Icon sets and fastfetch art don't follow themes, so a hook switches them.
hooks="$HOME/.config/omarchy/hooks/theme-set.d"
mkdir -p "$hooks"
cp "$src/hooks/omasidius" "$hooks/omasidius"

# Run this again after installing a new app to give it an icon too.
python3 "$src/icons/build.py"
omarchy theme set omasidius
omarchy icons set omasidius
omarchy dock background glassy
python3 "$src/bar/setup.py"
