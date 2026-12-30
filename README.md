<div align="center">

# OMASIDIUS

**Solitude.** Near-black, paper white, red spider lilies. The MiniNord / MiniAgent look.

For [Omarchy 4](https://omarchy.org)

<img src="fastfetch/omasidius.gif" width="320" alt="Animated fastfetch art">

</div>

![Preview](preview.png)

## Install or update

```bash
rm -rf ~/omasidius && git clone https://github.com/asidius/omasidius ~/omasidius && ~/omasidius/install.sh
```

## What you get

| Part | What it gets |
|---|---|
| Wallpaper | A 6.5 second intro, then an 8 second loop (petals, dust, glowing lilies, small frame details) |
| Windows | 1px paper border, 3px corners, no blur or shadow |
| Bar | Workspaces in Japanese numerals, current one in red |
| Menus, notifications, lock screen, btop | Dossier palette |
| Dock and launcher | Matching icons |
| fastfetch | Animated art in kitty |

## Controls

| I want to | Do this |
|---|---|
| Intro off or on | `omarchy theme bg intro toggle` |
| Loop off / default | `omarchy theme bg loops off` / `auto` |
| Icons for new apps | `~/omasidius/install.sh` |

## Remove the extras

```bash
rm ~/.config/omarchy/hooks/theme-set.d/omasidius
omarchy icons set papercraft
omarchy dock background auto
# only if the installer added its own workspaces widget
omarchy plugin enable omarchy.workspaces
omarchy plugin disable omasidius.workspaces
# browser theme colours
cd /etc/chromium/policies && sudo rm managed && sudo mv omarchy-managed managed
```

Your earlier fastfetch config is in `~/.config/fastfetch/` with a `.bak` ending.

## Rebuild the art

`python3 animate/wallpaper.py` and `python3 animate/fastfetch.py` (numpy, OpenCV, ffmpeg).

## Credits

Icon glyphs: Simple Icons (CC0), Material Design Icons (Apache 2.0).
