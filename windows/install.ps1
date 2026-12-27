# Omasidius for YASB: run once. Nothing from this script keeps running.
#   powershell -ExecutionPolicy Bypass -File .\install.ps1          install
#   powershell -ExecutionPolicy Bypass -File .\install.ps1 -Undo    show taskbar again, stop autostart
param([switch]$Undo)
$ErrorActionPreference = 'Stop'

Add-Type @"
using System;
using System.Runtime.InteropServices;
public static class Bar {
    [StructLayout(LayoutKind.Sequential)]
    public struct Data { public uint cbSize; public IntPtr hWnd; public uint msg; public uint edge;
                         public int left, top, right, bottom; public IntPtr lParam; }
    [DllImport("shell32.dll")] static extern IntPtr SHAppBarMessage(uint msg, ref Data d);
    [DllImport("user32.dll")] static extern IntPtr FindWindow(string cls, string title);
    public static void AutoHide(bool on) {
        var d = new Data();
        d.cbSize = (uint)Marshal.SizeOf(d);
        d.hWnd = FindWindow("Shell_TrayWnd", null);
        d.lParam = (IntPtr)(on ? 1 : 2);   // 1 auto-hide, 2 always on top
        SHAppBarMessage(10, ref d);        // ABM_SETSTATE
    }
}
"@

$yasbc = (Get-Command yasbc -ErrorAction SilentlyContinue).Source
if (-not $yasbc) { $yasbc = "$env:ProgramFiles\YASB\yasbc.exe" }
$hasYasb = Test-Path $yasbc

if ($Undo) {
    if ($hasYasb) { & $yasbc disable-autostart; & $yasbc stop }
    & (Join-Path $PSScriptRoot 'widgets\HideTaskbar\hide.ps1') -Show
    [Bar]::AutoHide($false)
    Write-Host "Taskbar restored. Replaced YASB files are saved as *.bak in $HOME\.config\yasb"
    return
}

# remove the earlier always-running HideTaskbar script, if it was installed
try { [Threading.EventWaitHandle]::OpenExisting('Local\HideTaskbarStop').Set() | Out-Null; Start-Sleep 1 } catch {}
Remove-Item "$env:APPDATA\Microsoft\Windows\Start Menu\Programs\Startup\HideTaskbar.lnk" -ErrorAction SilentlyContinue
Remove-Item "$env:LOCALAPPDATA\HideTaskbar" -Recurse -ErrorAction SilentlyContinue

$dir = Join-Path $HOME '.config\yasb'
if ($hasYasb) { try { & $yasbc stop } catch {} }
foreach ($f in 'config.yaml', 'themes\omasidius.qml', 'layouts\omasidius.qml',
               'widgets\Clock\Clock.qml', 'widgets\WindowsDesktops\WindowsDesktops.qml',
               'widgets\QuickLaunch\QuickLaunch.qml', 'widgets\HideTaskbar\HideTaskbar.qml',
               'widgets\HideTaskbar\hide.ps1') {
    $to = Join-Path $dir $f
    New-Item -ItemType Directory -Force (Split-Path $to) | Out-Null
    if ((Test-Path $to) -and -not (Test-Path "$to.bak")) { Copy-Item $to "$to.bak" }
    Copy-Item (Join-Path $PSScriptRoot $f) $to -Force
    Write-Host "Copied $to"
}

[Bar]::AutoHide($true)
Write-Host 'Taskbar set to auto-hide.'

if ($hasYasb) {
    & $yasbc enable-autostart
    & $yasbc start
} else {
    Write-Host 'YASB not found. Install it (winget install --id AmN.yasb), then run this again.'
}
