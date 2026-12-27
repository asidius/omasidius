# Omasidius

Vintage record sleeve theme for Omarchy 4: pressed-vinyl black, cream print, smoked glass. Comes in two variants.

| Omasidius | Omasidius On Air |
|---|---|
| ![Omasidius](preview.png) | ![Omasidius On Air](on-air/preview.png) |
| Cream borders, cream dock tiles | Green borders with a faint glow, round black dock badges |

*Previews are mockups.*

## Install

```bash
rm -rf ~/omasidius && git clone https://github.com/asidius/omasidius ~/omasidius && ~/omasidius/install.sh
```

Add `on-air` to the end for the green variant. It asks for your sudo password (see [Helium](#helium)).

- **Update:** run the same line. You stay on your current variant.
- **Switch:** pick `Omasidius` or `Omasidius On Air` in the theme picker. Icons and fastfetch art follow.
- **New apps:** run `~/omasidius/install.sh` again to give them icons.

`omarchy theme install` is not supported: it skips `hyprland.lua`, the icons, fastfetch and the hook.

## What you get

| Part | Both variants | On Air changes |
|---|---|---|
| Windows | 6px rounding, blur, shadow, terminal glass | Green border and faint glow |
| Bar, menus, notifications, lock screen | Smoked black, cream selection | Green borders |
| Dock and launcher icons | Matching set for every app | Round black badges |
| fastfetch | Record sleeve layout with art | Full figure over a pulsing green ring |
| Keyboard backlight | Cream | Green |
| Terminals, editors, btop, boot and login | Cream and ink palette | Green window border colour |
| Wallpapers | Three, all animated | Same |

Apps whose launcher entry points straight at an image file keep their own icon.

In kitty the fastfetch art is animated. Running `fastfetch` there clears the screen and scrollback first. For the still picture, set `"type": "auto"` and the `.png` in `~/.config/fastfetch/config.jsonc`.

## Where files go

| From | To |
|---|---|
| Theme files, `backgrounds/` | `~/.config/omarchy/themes/omasidius/` |
| The same, with `on-air/` on top | `~/.config/omarchy/themes/omasidius-on-air/` |
| `icons/build.py` output | `~/.config/omarchy/icons/omasidius/` and `omasidius-on-air/` |
| `fastfetch/` | `~/.config/fastfetch/` |
| `hooks/omasidius` | `~/.config/omarchy/hooks/theme-set.d/` |

Settings in `~/.config/hypr/looknfeel.lua` override the theme.

## Helium

Helium is not themed. `install.sh` moves `/etc/chromium/policies/managed` to `omarchy-managed`, links it back and removes the theme colour. Omarchy skips the link, so Chromium stops following theme colours too. Other policies still apply. Reinstalling Chromium from Omarchy undoes this; run `install.sh` again.

## Undo

Icons, fastfetch and the hook stay when you switch to another theme.

```bash
# hook
rm ~/.config/omarchy/hooks/theme-set.d/omasidius

# icons and dock
omarchy icons set papercraft
omarchy dock background auto

# fastfetch (without a backup, delete config.jsonc instead)
mv ~/.config/fastfetch/config.jsonc.bak ~/.config/fastfetch/config.jsonc

# browser theme colours
cd /etc/chromium/policies && sudo rm managed && sudo mv omarchy-managed managed
```

## Credits

Icon glyphs: Simple Icons (CC0), Material Design Icons (Apache 2.0).
