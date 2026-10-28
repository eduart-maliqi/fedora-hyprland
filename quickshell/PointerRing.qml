import QtQuick
import Quickshell
import Quickshell.Io
import Quickshell.Wayland

// Farbiger Ring um den Mauszeiger fürs Präsentieren (SUPER+Z, `qs ipc call pointer toggle`, siehe shell.qml).
// Hyprland meldet keine Zeigerbewegung an Quickshell → hypr/scripts/zeiger-position.py liefert die Position,
// läuft aber nur, solange der Ring an ist. Die Fenster sind klick-durchlässig (leere `mask`).
Scope {
    id: root
    property bool active: false
    property real px: -1000
    property real py: -1000

    Process {
        running: root.active
        command: [Theme.home + "/.config/hypr/scripts/zeiger-position.py"]
        stdout: SplitParser {
            onRead: data => {
                const p = data.split(" ")
                root.px = parseFloat(p[0])
                root.py = parseFloat(p[1])
            }
        }
    }

    Variants {
        model: Quickshell.screens
        delegate: Component {
            PanelWindow {
                required property var modelData
                screen: modelData
                anchors { top: true; bottom: true; left: true; right: true }
                exclusionMode: ExclusionMode.Ignore
                color: "transparent"
                mask: Region {}
                visible: root.active
                WlrLayershell.layer: WlrLayer.Overlay
                WlrLayershell.namespace: "golden-pointer"

                Rectangle {
                    width: 72; height: 72; radius: 36
                    x: root.px - modelData.x - width / 2
                    y: root.py - modelData.y - height / 2
                    color: Theme.accentA(0.22)
                    border.width: 4
                    border.color: Theme.accent
                }
            }
        }
    }
}
