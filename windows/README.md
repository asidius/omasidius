# Omasidius for Windows (YASB)

Omarchy-style top bar: menu, desktops, pinned and open apps, clock, tray, Wi-Fi, volume, CPU, RAM, GPU, battery, notifications, power.

1. Install YASB: `winget install --id AmN.yasb`
2. In this folder: `powershell -ExecutionPolicy Bypass -File .\install.ps1`

Undo: add `-Undo`.

| File | Destination |
|---|---|
| `config.yaml` | `%USERPROFILE%\.config\yasb\config.yaml` |
| `styles.css` | `%USERPROFILE%\.config\yasb\styles.css` |

- Pin an app: right-click its taskbar icon.
- Pin a tray icon: Alt + drag or Alt + click.
- The taskbar is auto-hidden, so it still appears at the bottom screen edge.
