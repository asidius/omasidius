# Omasidius

Vintage record sleeve theme for Omarchy: pressed-vinyl black, cream print, smoked glass.

## Install

```bash
rm -rf ~/omasidius && git clone https://github.com/asidius/omasidius ~/omasidius && ~/omasidius/install.sh
```

Run the same line to update.

`omarchy theme install` also works, but Omarchy ignores `hyprland.lua` from cloned themes, so you get colours only.

## On Air

Green variant: glowing focused window, green borders and keyboard backlight, round black dock icons, ringed fastfetch portrait.

```bash
~/omasidius/install.sh on-air
```

After that, switch between `Omasidius` and `Omasidius On Air` in the theme picker. A hook (`~/.config/omarchy/hooks/theme-set.d/omasidius`) switches the icons and fastfetch art with it. Remove the hook if you undo the icons or fastfetch below.

## Includes

| File | Covers |
|---|---|
| `colors.toml` | Terminals, Neovim, VS Code, Obsidian, boot splash, login and everything else Omarchy generates |
| `hyprland.lua` | Rounded windows, gradient borders, shadow, blur, terminal glass |
| `shell.toml` | Bar, menu, launcher, notifications, popups, lock screen |
| `btop.theme` | btop |
| `icons/` | Cream tile icon set for the dock and launcher |
| `keyboard.rgb` | Keyboard backlight |
| `backgrounds/` | Eight wallpapers |
| `fastfetch/` | fastfetch layout and art, installed to `~/.config/fastfetch/` |

Helium is not themed. `install.sh` moves `/etc/chromium/policies/managed` to `omarchy-managed`, links it back and removes the theme colour. Omarchy skips the link, so Chromium stops following theme colours too. Its other policies still apply. Reinstalling Chromium from Omarchy undoes this; run `install.sh` again.

Undo:

```bash
cd /etc/chromium/policies && sudo rm managed && sudo mv omarchy-managed managed
```

Settings in `~/.config/hypr/looknfeel.lua` override the theme.

fastfetch stays when you switch themes. To undo: `mv ~/.config/fastfetch/config.jsonc.bak ~/.config/fastfetch/config.jsonc`, or delete `config.jsonc` if there is no backup.

Icons also stay when you switch themes. Undo with `omarchy icons set papercraft` and `omarchy dock background auto`. Glyphs: Simple Icons (CC0), Material Design Icons (Apache 2.0).
