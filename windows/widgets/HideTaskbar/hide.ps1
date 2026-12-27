# Hides (or with -Show restores) the Windows taskbar once, then exits.
param([switch]$Show)
Add-Type @"
using System;
using System.Text;
using System.Diagnostics;
using System.Runtime.InteropServices;
public static class Tray {
    delegate bool EnumProc(IntPtr h, IntPtr p);
    [DllImport("user32.dll")] static extern bool EnumWindows(EnumProc f, IntPtr p);
    [DllImport("user32.dll")] static extern int GetClassName(IntPtr h, StringBuilder s, int n);
    [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
    [DllImport("user32.dll")] static extern bool ShowWindow(IntPtr h, int cmd);
    public static void Set(int cmd) {
        EnumWindows((h, p) => {
            var s = new StringBuilder(64);
            GetClassName(h, s, 64);
            var c = s.ToString();
            if (c == "Shell_TrayWnd" || c == "Shell_SecondaryTrayWnd") {
                uint pid;
                GetWindowThreadProcessId(h, out pid);
                // YASB's tray has a window of the same class, so only touch Explorer's
                if (Process.GetProcessById((int)pid).ProcessName == "explorer") ShowWindow(h, cmd);
            }
            return true;
        }, IntPtr.Zero);
    }
}
"@
if ($Show) { [Tray]::Set(5) } else { Start-Sleep 3; [Tray]::Set(0) }
