<div align="center">

# OMASIDIUS

**A record sleeve for your desktop.** Pressed-vinyl black, cream print, smoked glass, rain on the window.

For [Omarchy 4](https://omarchy.org)

<img src="fastfetch/omasidius.gif" width="320" alt="Animated fastfetch art">

</div>

## Drop the needle

```bash
rm -rf ~/omasidius && git clone https://github.com/asidius/omasidius ~/omasidius && ~/omasidius/install.sh
```

It asks for your sudo password once, to keep [Helium unthemed](#helium). Run the same line any time to update.

## Pick your side

| Side A: **Omasidius** | Side B: **On Air** |
|---|---|
| ![Omasidius](preview.png) | ![Omasidius On Air](on-air/preview.png) |
| Cream borders, cream dock tiles | Green borders, faint glow, round black dock badges |
| `~/omasidius/install.sh` | `~/omasidius/install.sh on-air` |

Already installed? Switch in the theme picker. Icons and fastfetch art follow. *Previews are mockups.*

## Tracklist: the wallpapers

All three loop: rain outside, lamp flicker, steam off the mug.

| 1. Cat ears | 2. Ponytail | 3. Beanie |
|---|---|---|
| ![Cat ears](backgrounds/1-study-cat-ears.jpg) | ![Ponytail](backgrounds/2-study-ponytail.jpg) | ![Beanie](backgrounds/3-study-beanie.jpg) |

## Controls

| I want to | Do this |
|---|---|
| Next wallpaper | `omarchy theme bg next` |
| Switch to Side A | `omarchy theme set omasidius` |
| Switch to Side B | `omarchy theme set omasidius-on-air` |
| See the sleeve notes | `fastfetch` |
| Icons for newly installed apps | `~/omasidius/install.sh` |

## In the sleeve

| Part | What it gets |
|---|---|
| Windows | 6px rounding, blur, shadow, terminal glass |
| Bar, menus, notifications, lock screen | Smoked black |
| Dock and launcher | A matching icon set |
| Terminals, editors, btop, boot and login | Cream and ink palette |
| Keyboard backlight | Cream, or green on Side B |
| fastfetch | Record sleeve layout, animated in kitty |

## Skips and scratches

<details>
<summary><b>I want the wallpapers to hold still</b></summary>

```bash
mkdir -p ~/.config/owe && printf '[loops]\nmode = "off"\n' > ~/.config/owe/loops.toml && owe reload-config
```

Delete `~/.config/owe/loops.toml` and run `owe reload-config` to resume. Depends on your OWE version supporting this file.
</details>

<details>
<summary><b>fastfetch clears my terminal, or I want a still picture</b></summary>

The animated art clears the screen and scrollback in kitty. In `~/.config/fastfetch/config.jsonc`, set `"type": "auto"` and change `omasidius.gif` to `omasidius.png`. Do the same if another terminal shows the wrong logo. The installer resets this on update.
</details>

<details>
<summary><b>An app still has its old icon</b></summary>

Run the installer again. Apps whose launcher points straight at an image file keep their own icon.
</details>

<details>
<summary><b>My window settings ignore the theme</b></summary>

`~/.config/hypr/looknfeel.lua` overrides the theme.
</details>

<details>
<summary><b><code>omarchy theme install</code></b></summary>

Not supported. It skips `hyprland.lua`, the icons, fastfetch and the hook. Use the install line above.
</details>

## Where files go

| From | To |
|---|---|
| Theme files, `backgrounds/` | `~/.config/omarchy/themes/omasidius/` |
| The same, with `on-air/` on top | `~/.config/omarchy/themes/omasidius-on-air/` |
| `icons/build.py` output | `~/.config/omarchy/icons/omasidius/` and `omasidius-on-air/` |
| `fastfetch/` | `~/.config/fastfetch/` |
| `hooks/omasidius` | `~/.config/omarchy/hooks/theme-set.d/` |

## Helium

Helium is not themed. `install.sh` moves `/etc/chromium/policies/managed` to `omarchy-managed`, links it back and removes the theme colour. Omarchy skips the link, so Chromium stops following theme colours too. Other policies still apply. Reinstalling Chromium from Omarchy undoes this; run `install.sh` again.

## Eject

Icons, fastfetch and the hook stay when you switch themes. To remove them:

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

## Japanese workspace numbers

`bash workspaces.sh` shows 一 to 十 on the bar, the current one in the accent colour, and a gamepad for gaming (workspace 1 on DP-3; `bash workspaces.sh <number> <monitor>` changes it). Undo with `omarchy plugin remove $USER.workspaces`.
