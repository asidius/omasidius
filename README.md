<div align="center">

# OMASIDIUS

**Solitude.** Near-black, paper white, red spider lilies.

For [Omarchy 4](https://omarchy.org)

<img src="extras/fastfetch/omasidius.gif" width="320" alt="Animated fastfetch art">

</div>

![Preview](preview.png)

## Install

```bash
omarchy theme install https://github.com/asidius/omasidius.git
```

Or press `Super + Space`, choose _Appearance > Theme > Install_ and paste the link.

This gives you the wallpaper with its intro and loop, the bar, menus, notifications, lock screen, terminal, btop and boot screens.

## Full setup

Omarchy doesn't let an installed theme touch Discord, icons or window corners. One more command does:

```bash
~/.config/omarchy/themes/omasidius/install.sh
```

| Part | What it gets |
|---|---|
| Discord | Matching theme, switched on for you |
| Windows | 1px paper border, 3px corners, no blur or shadow |
| Icons | One matching set for the dock and launcher |
| Bar | Workspaces in Japanese numerals, current one in red |
| fastfetch | Animated art in kitty |
| Helium | Keeps its own colours (asks for your password once) |

Run it again after installing new apps, and they get icons too.

**Update:** run both commands again.

**Remove:** `~/.config/omarchy/themes/omasidius/install.sh --remove`

## Discord

You need [Vencord](https://vencord.dev), [Vesktop](https://vesktop.dev) or Equicord. The setup finds them, Flatpak versions included.

1. Run the full setup above.
2. Quit Discord from the tray and open it again. Keep Discord in dark mode.

It follows your system: the Discord theme leaves when you switch to another Omarchy theme and returns with Omasidius.

**Without the setup, or on another system:** in Discord's Settings > Vencord > Themes > Online Themes, paste:

```
https://raw.githubusercontent.com/asidius/omasidius/main/vencord.theme.css
```

Use one way, not both, and turn other Discord themes off. To make her fainter or stronger behind messages, change `--oma-her-chat` near the top of the file.

If you use [Theme Hook Manager](https://github.com/OldJobobo/theme-hook-plugin-manager), it picks up `vencord.theme.css` too.

## Wallpaper controls

| I want to | Do this |
|---|---|
| Intro off or on | `omarchy theme bg intro toggle` |
| Loop off / default | `omarchy theme bg loops off` / `auto` |

The loop is 30 fps H.264, and Omarchy stops it on battery.

## On Windows

See [`windows/`](windows/README.md).

## Rebuild the art

The scripts in `extras/animate/` redraw everything from `originals/`: `wallpaper.py`, `fastfetch.py`, `splash.py` and `discord.py` (numpy, OpenCV, ffmpeg).

## Credits

Discord layout: [midnight](https://github.com/refact0r/midnight-discord) by refact0r (MIT). Icon glyphs: Simple Icons (CC0), Material Design Icons (Apache 2.0).
