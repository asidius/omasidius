# Omasidius for Windows (YASB 3.0)

Omarchy-style top bar: launcher, desktops, pinned and open apps, clock, tray, Wi-Fi, volume, CPU, RAM, GPU, battery, notifications, power.

1. Install YASB: `winget install --id AmN.yasb`
2. In this folder: `powershell -ExecutionPolicy Bypass -File .\install.ps1`

Undo: add `-Undo`.

The installer copies `config.yaml`, `themes\`, `layouts\` and `widgets\` to `%USERPROFILE%\.config\yasb\`.

- Pin an app: right-click its taskbar icon.
- Pin a tray icon: Alt + click.
- The taskbar is hidden once each time YASB starts. If Explorer restarts, reload YASB from its tray icon.
