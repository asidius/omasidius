#!/usr/bin/env python3
"""Turn vencord.theme.css on in every installed Vencord or Equicord client."""
import json
from pathlib import Path

home, flatpak, name = Path.home(), Path.home() / ".var/app", "vencord.theme.css"
apps = [home / ".config" / a for a in ("Vencord", "vesktop", "Equicord", "equibop")] + [
    flatpak / "com.discordapp.Discord/config/Vencord",
    flatpak / "dev.vencord.Vesktop/config/vesktop",
    flatpak / "io.github.equicord.equibop/config/equibop"]

found = [a for a in apps if (a / "themes" / name).exists()]
if not found:
    print("Discord: no Vencord, Vesktop or Equicord found, skipped. Install one and run this again.")
for app in found:
    path = app / "settings/settings.json"
    try:
        settings = json.loads(path.read_text()) if path.exists() else {}
        on = settings.setdefault("enabledThemes", [])
        others = [t for t in on + settings.get("themeLinks", []) if t != name and not t.startswith("//")]
        if name not in on:
            on.append(name)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(settings, indent=4))
    except (ValueError, TypeError, AttributeError):
        print(f"Discord: could not read {path}. Turn Omasidius on in Settings > Vencord > Themes.")
        continue
    print(f"Discord: Omasidius is on in {app.name}. Quit Discord from the tray and reopen it.")
    if others:
        print(f"  Other themes are on too and will clash, turn them off: {', '.join(others)}")
