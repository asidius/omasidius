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
| `fastfetch/` | fastfetch layout and art, installed to `~/.config/fastfetch/` |

Helium is not themed: `install.sh` removes `/etc/chromium/policies/managed` if it only holds Omarchy's colour. This also stops Chromium following theme colours. Undo with `sudo install -d -m 755 /etc/chromium/policies/managed`.

Settings in `~/.config/hypr/looknfeel.lua` override the theme.

fastfetch stays when you switch themes. To undo: `mv ~/.config/fastfetch/config.jsonc.bak ~/.config/fastfetch/config.jsonc`, or delete `config.jsonc` if there is no backup.
