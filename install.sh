#!/bin/bash
# Sets up what `omarchy theme install` can't: Discord, icons, workspaces, fastfetch and window corners.
# Safe to run again, for example after installing new apps. Undo it with: install.sh --remove
set -euo pipefail

src=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
dest="$HOME/.config/omarchy/themes/omasidius"
hook="$HOME/.config/omarchy/hooks/theme-set.d/omasidius"
ff="$HOME/.config/fastfetch"
policy=/etc/chromium/policies/managed
real=/etc/chromium/policies/omarchy-managed

if [[ ${1:-} == --remove ]]; then
  if [[ -f $hook ]]; then
    bash "$hook" removed
    rm "$hook"
  fi
  omarchy dock background auto || true
  if [[ -d $HOME/.config/omarchy/plugins/omasidius.workspaces ]]; then
    omarchy plugin enable omarchy.workspaces || true
    omarchy plugin disable omasidius.workspaces || true
    rm -rf "$HOME/.config/omarchy/plugins/omasidius.workspaces"
  fi
  if grep -qs "O M A S I D I U S" "$ff/config.jsonc"; then
    rm "$ff/config.jsonc"
    backup=$(ls -t "$ff"/config.jsonc.*.bak 2>/dev/null | head -n1 || true)
    if [[ -n $backup ]]; then mv "$backup" "$ff/config.jsonc"; fi
  fi
  rm -f "$ff"/omasidius.{png,gif}
  rm -rf "$HOME/.config/omarchy/icons/omasidius" "$HOME/.local/state/omasidius"
  if [[ -L $policy && -d $real ]]; then
    echo "Letting Omarchy colour the browser again (sudo)"
    sudo rm "$policy"
    sudo mv "$real" "$policy"
  fi
  if [[ -d $dest ]]; then omarchy theme remove omasidius; fi
  exit 0
fi

# Run from a clone elsewhere: put the theme in place and carry on from there.
if [[ $src != "$dest" ]]; then
  rm -rf "$dest"
  mkdir -p "$dest"
  cp -r "$src"/* "$dest/"
  exec "$dest/install.sh"
fi

# Omarchy ignores hyprland.lua in a theme that is a git clone. Set the clone aside,
# and it counts as your own theme.
if [[ -d $src/.git ]]; then
  rm -rf "$src/.repo"
  mv "$src/.git" "$src/.repo"
fi

# OWE plays the wallpaper's intro and loop.
command -v owe >/dev/null || omarchy pkg add owe

# fastfetch. Whatever you had is kept beside it.
mkdir -p "$ff"
if [[ -f $ff/config.jsonc ]] && ! grep -q "O M A S I D I U S" "$ff/config.jsonc"; then
  cp "$ff/config.jsonc" "$ff/config.jsonc.$(date +%Y%m%d-%H%M%S).bak"
fi
cp "$src"/extras/fastfetch/{config.jsonc,omasidius.png,omasidius.gif} "$ff/"
# Kitty can animate the art. Elsewhere the config keeps the still picture.
if command -v kitten >/dev/null; then
  sed -i 's/"type": "auto"/"type": "kitty-icat"/; s/omasidius\.png"/omasidius.gif"/' "$ff/config.jsonc"
fi

# Helium is not to be themed. It reads Chromium's policy folder, where Omarchy writes
# the theme colour on every switch. Omarchy skips that folder when it is a symlink,
# while the browser still follows it. Needs sudo once.
if compgen -c helium >/dev/null && [[ -d $policy && ! -L $policy ]]; then
  echo "Stopping Omarchy from colouring Helium (sudo)"
  sudo rm -f "$policy/color.json"
  sudo rm -rf "$real"
  sudo mv "$policy" "$real"
  sudo ln -s "$real" "$policy"
fi

python3 "$src/extras/icons/build.py"
mkdir -p "$(dirname "$hook")"
cp "$src/extras/hook" "$hook"

# Switching runs the hook. If Omasidius is already on, refresh it and keep the wallpaper.
if [[ $(cat "$HOME/.local/state/omarchy/current/theme.name" 2>/dev/null) == omasidius ]]; then
  omarchy theme refresh
else
  omarchy theme set omasidius
fi
bash "$hook" omasidius
omarchy icons set omasidius
omarchy dock background glassy
python3 "$src/extras/bar/setup.py"
python3 "$src/extras/discord.py"
echo "Done."
