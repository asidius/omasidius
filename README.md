# Omasidius

Vintage record sleeve theme for Omarchy: pressed-vinyl black, cream print, smoked glass.

## Install

```bash
rm -rf ~/omasidius && git clone https://github.com/asidius/omasidius ~/omasidius && ~/omasidius/install.sh
```

Run the same line to update.

`omarchy theme install` also works, but Omarchy ignores `hyprland.lua` from cloned themes, so you get colours only.

## Includes

| File | Covers |
|---|---|
| `colors.toml` | Terminals, Neovim, VS Code, Obsidian, boot splash, login and everything else Omarchy generates |
| `hyprland.lua` | Rounded windows, gradient borders, shadow, blur, terminal glass |
| `shell.toml` | Bar, menu, launcher, notifications, popups, lock screen |
| `btop.theme` | btop |
| `keyboard.rgb` | Keyboard backlight |
| `backgrounds/` | Wallpaper |

Helium is not themed. Settings in `~/.config/hypr/looknfeel.lua` override the theme.
