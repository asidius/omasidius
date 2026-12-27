#!/bin/bash
# Installs Omasidius as your own theme (not a git clone), so Omarchy also
# applies hyprland.lua: rounding, blur, shadows, gradient borders.
set -euo pipefail

src=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
themes="$HOME/.config/omarchy/themes"
dest="$themes/omasidius"
onair="$themes/omasidius-on-air"

# "install.sh on-air" switches to the green variant. Without an argument, the
# variant you are already on is kept.
current=$(cat "$HOME/.local/state/omarchy/current/theme.name" 2>/dev/null || true)
theme=omasidius
[[ ${1:-} == on-air || ( -z ${1:-} && $current == omasidius-on-air ) ]] && theme=omasidius-on-air

if [[ $src == "$dest" || $src == "$onair" ]]; then
  echo "Run this from a separate clone, not from $dest" >&2
  exit 1
fi

rm -rf "$dest"
mkdir -p "$dest"
cp -r "$src"/{backgrounds,colors.toml,hyprland.lua,shell.toml,btop.theme,keyboard.rgb} "$dest/"
cp "$src"/fastfetch/omasidius.{png,gif} "$dest/"
[[ -f $src/preview.png ]] && cp "$src/preview.png" "$dest/"

# On Air is the same theme with the files in on-air/ laid over it.
rm -rf "$onair"
cp -r "$dest" "$onair"
cp "$src"/on-air/* "$onair/"

# fastfetch is not part of Omarchy's theme system, so it goes in your config.
# A config you already had is kept once as config.jsonc.bak.
ff="$HOME/.config/fastfetch"
mkdir -p "$ff"
if [[ -f $ff/config.jsonc && ! -e $ff/config.jsonc.bak ]] && ! grep -q omasidius "$ff/config.jsonc"; then
  cp "$ff/config.jsonc" "$ff/config.jsonc.bak"
fi
cp "$src"/fastfetch/{config.jsonc,omasidius.png,omasidius.gif} "$ff/"
# Kitty can animate the art. Elsewhere the config keeps the still picture.
if command -v kitten >/dev/null; then
  sed -i 's/"type": "auto"/"type": "kitty-icat"/; s/omasidius\.png"/omasidius.gif"/' "$ff/config.jsonc"
fi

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

# Icon sets and fastfetch art don't follow themes, so a hook switches them.
hooks="$HOME/.config/omarchy/hooks/theme-set.d"
mkdir -p "$hooks"
cp "$src/hooks/omasidius" "$hooks/omasidius"

# Matching dock and launcher icons, on a frosted shelf. Run this again after
# installing a new app to give it an icon too.
python3 "$src/icons/build.py"
python3 "$src/icons/build.py" on-air
omarchy theme set "$theme"
omarchy icons set "$theme"
omarchy dock background glassy
