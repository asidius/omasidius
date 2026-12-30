#!/bin/bash
# Japanese workspace numbers on the Omarchy bar, and a gamepad for gaming.
#   bash workspaces.sh            gaming = workspace 1 on DP-3
#   bash workspaces.sh 2 HDMI-A-1 gaming = another workspace and monitor
# Undo: omarchy plugin remove $USER.workspaces
set -euo pipefail
slot=${1:-1}
monitor=${2:-DP-3}
dir="$HOME/.config/omarchy/plugins/$USER.workspaces"
[[ -d $dir ]] || omarchy plugin clone omarchy.workspaces
python3 - "$dir/Workspaces.qml" "$slot" "$monitor" <<'PY'
import re, sys
path, slot, monitor = sys.argv[1:]
src = open(path, encoding='utf-8').read()
label = ('text: (root.monitorName === "%s" && slot === %d) ? "\\udb80\\udeb4" : '
         '(["一","二","三","四","五","六","七","八","九","十"][slot - 1] || String(slot))\n'
         '        active: shown // omasidius') % (monitor, int(slot))
src, n = re.subn(r'text: [^\n]*(\n        active: shown // omasidius)?', lambda m: label, src, count=1) \
    if 'readonly property int slot:' in src else (src, 0)
if not n:
    sys.exit('Workspaces.qml has changed upstream; nothing edited')
open(path, 'w', encoding='utf-8').write(src)
PY
omarchy restart shell
echo "Done. Gaming = workspace $slot on $monitor"
