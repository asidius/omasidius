# Omasidius for Windhawk

An alternative to the YASB bar. Run `..\install.ps1 -Undo` first.

## Taskbar on top for Windows 11
Install, no settings.

## Taskbar height and icon size
TaskbarHeight 30, IconSize 16, TaskbarButtonWidth 32, IconSizeSmall 16, TaskbarButtonWidthSmall 32.

## Taskbar Clock Customization
| Setting | Value |
|---|---|
| ShowSeconds | off |
| TimeFormat | `HH':'mm` |
| DateFormat | `dd MMM` |
| TopLine | `CPU %cpu%  RAM %ram%  GPU %gpu%   %weekday%, %date%  %time%` |
| MiddleLine, BottomLine | empty |

## Windows 11 Taskbar Styler
Advanced tab, Mod settings: paste `taskbar-styler.json` and save.

## Windows 11 Start Menu Styler
Advanced tab, Mod settings: paste `start-menu-styler.json` and save.

For a flat app list, not folders:
`reg add HKCU\Software\Microsoft\Windows\CurrentVersion\Start /v AllAppsViewMode /t REG_DWORD /d 2 /f` then restart Explorer.

## Windows 11 Notification Center Styler
Advanced tab, Mod settings: paste `notification-center-styler.json` and save.

## Windows settings
Personalisation > Taskbar: Search hidden, Task view off, alignment centre.
