import QtQuick
import Yasb.Bar

Bar {
    id: bar

    color: theme.bar.background
    radius: 0
    padding: 8
    spacing: 10

    // Omarchy's cream border gradient, as a line under the bar
    Rectangle {
        parent: bar.background
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        height: 2
        gradient: Gradient {
            orientation: Gradient.Horizontal
            GradientStop { position: 0.0; color: "#f4ecd8" }
            GradientStop { position: 0.5; color: "#38342c" }
            GradientStop { position: 1.0; color: "#f4ecd8" }
        }
    }
}
