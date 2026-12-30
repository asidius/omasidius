#!/usr/bin/env python3
"""Put Japanese workspaces on the Omarchy bar.

With Hyprsidius's workspaces widget on the bar, set its style and keep its features.
Otherwise swap Omarchy's widget for ours."""
import json, shutil, subprocess
from pathlib import Path

conf = Path.home() / ".config"
shell = conf / "omarchy/shell.json"
on_bar = shell.read_text() if shell.exists() else ""

def run(*args):
    subprocess.run(args, check=False, stdout=subprocess.DEVNULL)

if "hyprsidius.workspaces" in on_bar:
    path = conf / "hyprsidius/sizes.json"
    cfg = json.loads(path.read_text()) if path.exists() else {}
    bar = cfg.get("bar_symbols") or {}
    bar["style"] = "japanese"
    custom = {k: v for k, v in (bar.get("custom") or {}).items() if k not in ("1", "2", "3", "4", "5")}
    bar["custom"] = custom
    cfg["bar_symbols"] = bar
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(cfg, indent=2))
else:
    dest = conf / "omarchy/plugins/omasidius.workspaces"
    dest.mkdir(parents=True, exist_ok=True)
    for name in ("manifest.json", "Widget.qml"):
        shutil.copy(Path(__file__).parent / name, dest / name)
    run("omarchy-shell", "shell", "rescanPlugins")
    if "omasidius.workspaces" not in on_bar:
        run("omarchy", "plugin", "enable", "omasidius.workspaces", "--before", "omarchy.workspaces")
    # only drop Omarchy's once ours is really on the bar
    if shell.exists() and "omasidius.workspaces" in shell.read_text():
        run("omarchy", "plugin", "disable", "omarchy.workspaces")
