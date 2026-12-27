import QtQuick
import Yasb
import Yasb.Bar

// Invisible. Runs hide.ps1 once each time YASB starts; nothing stays running.
Item {
    required property BarBase bar
    implicitWidth: 0

    Process {
        command: ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                  decodeURIComponent(Qt.resolvedUrl("hide.ps1").toString().replace("file:///", ""))]
        shell: false
        Component.onCompleted: run()
    }
}
