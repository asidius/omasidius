import QtQuick
import Yasb.Themes

Theme {
    colors {
        text: "#d6cdb8"
        textSecondary: "#a69f8e"
        textTertiary: "#6f6a5e"
        textDisabled: "#5c574c"
        textOnAccent: "#0b0b0a"
        background: "#0b0b0a"
        backgroundSecondary: "#070707"
        card: "#1a1916"
        cardBorder: "#38342c"
        border: "#38342c"
        divider: "#38342c"
        hover: "#38342c"
        pressed: "#1a1916"
        selected: "#38342c"
        control: "#1a1916"
        controlHover: "#38342c"
        controlPressed: "#1a1916"
        controlBorder: "#38342c"
        accent: "#eadfc4"
        success: "#a7b08c"
        warning: "#d9bd7e"
        critical: "#cf7a6e"
    }

    bar {
        background: Qt.alpha("#0b0b0a", 0.92)
        font.family: "Cascadia Mono"
        font.pixelSize: 12
        iconFont.pixelSize: 14
    }

    popup {
        background: "#0b0b0a"
        border: "#8a8372"
        radius: 6
        gap: 6
        font.family: "Cascadia Mono"
    }

    menu {
        background: "#0b0b0a"
        border: "#8a8372"
        radius: 6
        font.family: "Cascadia Mono"
        font.pixelSize: 12
    }
}
