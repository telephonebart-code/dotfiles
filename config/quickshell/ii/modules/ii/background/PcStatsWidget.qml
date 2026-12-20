import QtQuick
import QtQuick.Layouts
import Quickshell.Io
import qs.modules.common

Item {
    id: root
    property int cpu: 0
    property int mem: 0
    property int bat: 0
    property color accent: Appearance.colors.colPrimary
    width: 230
    height: 150
    property real targetX: WidgetPositions.positions.pcStats.x
    property real targetY: WidgetPositions.positions.pcStats.y
    x: targetX
    y: targetY

    Rectangle {
        anchors.fill: parent
        radius: 20
        color: "#CC000000"
        border.width: 1
        border.color: root.accent
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 16
        spacing: 10

        Repeater {
            model: [
                { label: "Processeur", value: root.cpu },
                { label: "Mémoire", value: root.mem },
                { label: "Batterie", value: root.bat }
            ]

            delegate: ColumnLayout {
                id: row
                required property var modelData
                Layout.fillWidth: true
                spacing: 3

                RowLayout {
                    Layout.fillWidth: true
                    Text {
                        Layout.fillWidth: true
                        text: row.modelData.label
                        color: "white"
                        font.pixelSize: 13
                    }
                    Text {
                        text: row.modelData.value + " %"
                        color: root.accent
                        font.pixelSize: 13
                        font.bold: true
                    }
                }

                Rectangle {
                    Layout.fillWidth: true
                    Layout.preferredHeight: 6
                    radius: 3
                    color: Appearance.colors.colPrimaryContainer

                    Rectangle {
                        width: parent.width * Math.min(100, Math.max(0, row.modelData.value)) / 100
                        height: parent.height
                        radius: 3
                        color: root.accent
                    }
                }
            }
        }
    }

    // Lecture du processeur, de la mémoire et de la batterie toutes les 3 secondes
    Process {
        id: statsProc
        command: ["sh", "-c", "c=$(vmstat 1 2 | tail -1 | awk '{print 100-$15}'); m=$(free | awk '/Mem:/{print int($3/$2*100)}'); b=$(cat /sys/class/power_supply/BAT*/capacity 2>/dev/null | head -1); echo $c $m ${b:-0}"]
        stdout: StdioCollector {
            onStreamFinished: {
                const p = text.trim().split(" ")
                root.cpu = parseInt(p[0]) || 0
                root.mem = parseInt(p[1]) || 0
                root.bat = parseInt(p[2]) || 0
            }
        }
    }

    Timer {
        interval: 3000
        running: true
        repeat: true
        triggeredOnStart: true
        onTriggered: {
            if (!statsProc.running) statsProc.running = true
        }
    }

    // On peut déplacer le widget avec la souris
    MouseArea {
        anchors.fill: parent
        drag.target: root
        cursorShape: containsPress ? Qt.ClosedHandCursor : Qt.OpenHandCursor
        onReleased: {
            root.targetX = root.x
            root.targetY = root.y
            WidgetPositions.positions.pcStats.x = root.targetX
            WidgetPositions.positions.pcStats.y = root.targetY
        }
    }
}
