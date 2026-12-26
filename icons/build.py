#!/usr/bin/env python3
"""Build the Omasidius icon set: one cream tile with black ink for every app.

Known apps get a flat glyph. Anything else gets its own icon in greyscale on the
same tile. Glyphs: Simple Icons (CC0) and Material Design Icons (Apache 2.0).
"""
import base64, json, os, re, shutil, subprocess, sys
from pathlib import Path

HOME = Path.home()
HERE = Path(__file__).resolve().parent
# "on-air" draws round black badges with cream glyphs instead of cream tiles.
BADGE = sys.argv[1:] == ["on-air"]
OUT = HOME / ".config/omarchy/icons" / ("omasidius-on-air" if BADGE else "omasidius")
CREAM, INK, RING = "#eadfc4", "#0b0b0a", "#55524a"
GLYPHS = json.loads((HERE / "glyphs.json").read_text())

# First match wins, tested against the desktop entry's Icon= name.
RULES = [
    (r"discord|vesktop|vencord|webcord|equibop", "discord"),
    (r"^steam$", "steam"),
    (r"epic", "epicgames"),
    (r"spotify", "spotify"),
    (r"firefox", "firefox"),
    (r"obsidian", "obsidian"),
    (r"obsproject|^obs$", "obsstudio"),
    (r"signal", "signal"),
    (r"youtube", "youtube"),
    (r"github", "github"),
    (r"claude", "claude"),
    (r"nautilus|folio|dolphin|thunar|file-?manager|^files$|system-file-manager", "folder"),
    (r"chromium|google-chrome|web-browser|omarchy-browser", "web"),
    (r"terminal|^foot$|kitty|ghostty|alacritty|wezterm|konsole", "terminal"),
    (r"omarchy-agent|herdr", "robot"),
]
# Generic names whose art lives in system themes we don't search. Used only when
# the app has no icon of its own; anything unlisted gets the settings glyph.
FALLBACK = {"text-editor": "document", "document-print-preview": "document", "printer": "document",
            "map-globe": "web", "drive-removable-media": "folder", "security-medium": "lock"}
ALWAYS = ["steam", "vesktop", "discord", "omarchy-discord", "epic-games-launcher", "folio",
          "org.gnome.Nautilus", "web-browser", "foot", "kitty", "com.mitchellh.ghostty",
          "Alacritty", "omarchy-terminal", "omarchy-agent"]


def tile(inner):
    if BADGE:
        shape = f'<circle cx="256" cy="256" r="232" fill="{INK}" stroke="{RING}" stroke-width="18"/>'
    else:
        shape = (f'<rect x="24" y="24" width="464" height="464" rx="64" fill="{CREAM}"/>'
                 f'<rect x="44" y="44" width="424" height="424" rx="46" fill="none" stroke="{INK}" stroke-width="10"/>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            'width="512" height="512" viewBox="0 0 512 512">'
            f"{shape}{inner}</svg>\n")


def glyph(key):
    box, path = GLYPHS[key]
    # Qt's SVG renderer skips nested <svg>, so place the path with a transform.
    size = float(box.split()[2])
    return tile(f'<g transform="translate(106 106) scale({300 / size})">'
                f'<path fill="{CREAM if BADGE else INK}" d="{path}"/></g>')


def desktop_icons():
    dirs = [HOME / ".local/share/applications",
            Path("/var/lib/flatpak/exports/share/applications"),
            HOME / ".local/share/flatpak/exports/share/applications",
            Path("/usr/local/share/applications"), Path("/usr/share/applications")]
    names = set()
    for d in dirs:
        for f in d.glob("*.desktop"):
            m = re.search(r"^Icon=(.+)$", f.read_text(errors="ignore"), re.M)
            # A full path bypasses icon sets, so there is nothing to override.
            if m and "/" not in m[1]:
                names.add(m[1].strip())
    return names


def find_original(name):
    roots = [HOME / ".local/share/icons/hicolor", Path("/usr/share/icons/hicolor"),
             Path("/var/lib/flatpak/exports/share/icons/hicolor"),
             HOME / ".local/share/flatpak/exports/share/icons/hicolor"]
    found = []
    for root in roots:
        for f in root.glob(f"*/apps/{name}.*"):
            # Skip links that point at icons Omarchy drew itself.
            if f.suffix in (".svg", ".png") and "omarchy/current" not in os.path.realpath(f):
                size = re.match(r"(\d+)", f.parts[-3])
                found.append((10000 if f.suffix == ".svg" else int(size[1]) if size else 0, f))
    for ext in ("svg", "png", "xpm"):
        f = Path(f"/usr/share/pixmaps/{name}.{ext}")
        if f.exists():
            found.append((1, f))
    return max(found)[1] if found else None


def greyscale(source):
    magick = shutil.which("magick") or shutil.which("convert")
    run = subprocess.run(
        [magick, "-background", "none", "-density", "384", str(source), "-resize", "320x320",
         "-colorspace", "Gray", "-sigmoidal-contrast", "4,50%", "png32:-"],
        capture_output=True, timeout=30)
    if run.returncode or not run.stdout:
        return None
    data = base64.b64encode(run.stdout).decode()
    inset, side = (116, 280) if BADGE else (96, 320)
    return tile(f'<image x="{inset}" y="{inset}" width="{side}" height="{side}" xlink:href="data:image/png;base64,{data}"/>')


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir(parents=True)
    for name in sorted(desktop_icons() | set(ALWAYS)):
        key = next((k for pattern, k in RULES if re.search(pattern, name, re.I)), None)
        svg = glyph(key) if key else None
        if svg is None:
            source = find_original(name)
            svg = (greyscale(source) if source else None) or glyph(FALLBACK.get(name, "settings"))
        (OUT / f"{name}.svg").write_text(svg)


if __name__ == "__main__":
    main()
