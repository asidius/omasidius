import QtQuick
import QtQuick.Layouts
import Quickshell.Hyprland
import qs.Commons
import qs.Ui

// Workspaces as Japanese numerals, the current one included: 1-5 always, others while they exist.
BarWidget {
  id: root
  moduleName: "omasidius.workspaces"

  readonly property var kanji: ["一", "二", "三", "四", "五", "六", "七", "八", "九", "十"]
  readonly property var monitor: {
    var window = root.QsWindow.window
    return window && window.screen ? Hyprland.monitorFor(window.screen) : Hyprland.focusedMonitor
  }
  readonly property int current: monitor && monitor.activeWorkspace ? monitor.activeWorkspace.id : 0
  readonly property var busy: {
    var out = {}
    var all = Hyprland.workspaces.values
    for (var i = 0; i < all.length; i++)
      if (all[i].id > 0 && all[i].toplevels.values.length > 0) out[all[i].id] = true
    return out
  }
  readonly property var ids: {
    var out = [1, 2, 3, 4, 5]
    var all = Hyprland.workspaces.values
    for (var i = 0; i < all.length; i++)
      if (all[i].id > 5) out.push(all[i].id)
    return out.sort(function(a, b) { return a - b })
  }

  implicitWidth: grid.implicitWidth + (root.vertical ? 0 : Style.spaceReal(1.5))
  implicitHeight: grid.implicitHeight

  GridLayout {
    id: grid
    columns: root.vertical ? 1 : root.ids.length
    columnSpacing: root.vertical ? 0 : Style.space(1)
    rowSpacing: root.vertical ? Style.space(2) : 0

    Repeater {
      model: root.ids

      WidgetButton {
        required property int modelData
        readonly property bool shown: root.current === modelData

        bar: root.bar
        text: root.kanji[modelData - 1] || String(modelData)
        useActiveColor: false
        foreground: shown ? "#f4f1ea" : "#e4e0d8"
        opacity: shown || root.busy[modelData] ? 1 : 0.35
        horizontalMargin: 6
        verticalPadding: 6
        fixedWidth: root.vertical ? root.barSize : Style.space(20)
        fixedHeight: root.barSize
        onPressed: function() { Hyprland.dispatch("hl.dsp.focus({ workspace = \"" + modelData + "\" })") }

        Rectangle {
          z: -1
          anchors.centerIn: parent
          visible: parent.shown
          width: Style.space(18)
          height: Style.space(18)
          radius: Style.space(3)
          color: "#d9452f"
        }
      }
    }
  }
}
