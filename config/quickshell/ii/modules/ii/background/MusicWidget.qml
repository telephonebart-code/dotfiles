import QtQuick
import QtQuick.Layouts
import Quickshell.Services.Mpris
import qs.modules.common

Item {
    id: root
    property color accent: Appearance.colors.colPrimary
    readonly property var player: Mpris.players.values.length > 0 ? Mpris.players.values[0] : null
    width: 230
    height: 100
    property real targetX: WidgetPositions.positions.music.x
    property real targetY: WidgetPositions.positions.music.y
    x: targetX
    y: targetY

    Rectangle {
        anchors.fill: parent
        radius: 20
        color: "#CC000000"
        border.width: 1
        border.color: root.accent
    }

    // On peut déplacer le widget avec la souris (déclaré en premier : les boutons restent cliquables)
    MouseArea {
        anchors.fill: parent
        drag.target: root
        cursorShape: containsPress ? Qt.ClosedHandCursor : Qt.OpenHandCursor
        onReleased: {
            root.targetX = root.x
            root.targetY = root.y
            WidgetPositions.positions.music.x = root.targetX
            WidgetPositions.positions.music.y = root.targetY
        }
    }

    RowLayout {
        anchors.fill: parent
        anchors.margins: 14
        spacing: 12

        Rectangle {
            Layout.preferredWidth: 64
            Layout.preferredHeight: 64
            Layout.alignment: Qt.AlignVCenter
            radius: 10
            color: Appearance.colors.colPrimaryContainer
            border.width: 1
            border.color: root.accent

            Image {
                anchors.fill: parent
                anchors.margins: 2
                fillMode: Image.PreserveAspectCrop
                source: root.player ? root.player.trackArtUrl : ""
            }
        }

        ColumnLayout {
            Layout.fillWidth: true
            Layout.alignment: Qt.AlignVCenter
            spacing: 4

            Text {
                Layout.fillWidth: true
                text: root.player ? (root.player.trackTitle || "Sans titre") : "Aucun média"
                color: "white"
                font.pixelSize: 14
                font.bold: true
                elide: Text.ElideRight
            }

            Text {
                Layout.fillWidth: true
                text: root.player ? root.player.trackArtist : ""
                color: Appearance.colors.colTertiary
                font.pixelSize: 12
                elide: Text.ElideRight
            }

            RowLayout {
                spacing: 18

                Text {
                    text: "«"
                    color: root.accent
                    font.pixelSize: 20
                    font.bold: true
                    MouseArea {
                        anchors.fill: parent
                        anchors.margins: -6
                        cursorShape: Qt.PointingHandCursor
                        onClicked: if (root.player) root.player.previous()
                    }
                }

                Text {
                    text: (root.player && root.player.isPlaying) ? "❚❚" : "▶"
                    color: root.accent
                    font.pixelSize: 18
                    MouseArea {
                        anchors.fill: parent
                        anchors.margins: -6
                        cursorShape: Qt.PointingHandCursor
                        onClicked: if (root.player) root.player.togglePlaying()
                    }
                }

                Text {
                    text: "»"
                    color: root.accent
                    font.pixelSize: 20
                    font.bold: true
                    MouseArea {
                        anchors.fill: parent
                        anchors.margins: -6
                        cursorShape: Qt.PointingHandCursor
                        onClicked: if (root.player) root.player.next()
                    }
                }
            }
        }
    }
}
