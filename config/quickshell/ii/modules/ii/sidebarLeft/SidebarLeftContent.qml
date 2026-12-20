import QtQuick
import QtQuick.Layouts
import Quickshell
import Quickshell.Widgets
import qs.modules.common
import qs.modules.common.functions

Item {
    id: root
    required property var scopeRoot
    property int sidebarPadding: 10
    property int tabCount: 1
    property color accent: Appearance.colors.colPrimary
    property string search: ""
    anchors.fill: parent

    function focusActiveItem() {
        searchInput.forceActiveFocus()
    }

    ScriptModel {
        id: appModel
        values: {
            const q = root.search.toLowerCase()
            return Array.from(DesktopEntries.applications.values)
                .filter(a => !a.noDisplay && (q === "" || a.name.toLowerCase().includes(q)))
                .sort((a, b) => a.name.localeCompare(b.name))
        }
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: root.sidebarPadding
        spacing: root.sidebarPadding

        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: 40
            radius: 14
            color: Appearance.colors.colPrimaryContainer
            border.width: 1
            border.color: root.accent

            TextInput {
                id: searchInput
                anchors.fill: parent
                anchors.leftMargin: 14
                anchors.rightMargin: 14
                verticalAlignment: TextInput.AlignVCenter
                color: "white"
                font.pixelSize: 14
                clip: true
                onTextChanged: root.search = text

                Text {
                    visible: searchInput.text === ""
                    anchors.verticalCenter: parent.verticalCenter
                    text: "Rechercher une application..."
                    color: ColorUtils.transparentize(Appearance.colors.colPrimary, 0.4)
                    font.pixelSize: 14
                }
            }
        }

        GridView {
            id: grid
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            cellWidth: Math.floor(width / 3)
            cellHeight: 100
            model: appModel

            delegate: Item {
                id: cell
                required property var modelData
                width: grid.cellWidth
                height: grid.cellHeight

                Rectangle {
                    anchors.fill: parent
                    anchors.margins: 4
                    radius: 14
                    color: mouse.containsMouse ? Appearance.colors.colPrimaryContainer : "transparent"
                    border.width: 0
                    border.color: root.accent
                }

                ColumnLayout {
                    anchors.centerIn: parent
                    width: parent.width - 12
                    spacing: 4

                    IconImage {
                        Layout.alignment: Qt.AlignHCenter
                        implicitSize: 40
                        source: Quickshell.iconPath(cell.modelData.icon, "application-x-executable")
                    }

                    Text {
                        Layout.fillWidth: true
                        horizontalAlignment: Text.AlignHCenter
                        text: cell.modelData.name
                        color: "white"
                        elide: Text.ElideRight
                        font.pixelSize: 12
                    }
                }

                MouseArea {
                    id: mouse
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onClicked: cell.modelData.execute()
                }
            }
        }
    }
}
