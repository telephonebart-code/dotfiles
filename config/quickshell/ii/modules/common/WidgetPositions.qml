pragma Singleton
pragma ComponentBehavior: Bound
import QtQuick
import Quickshell
import Quickshell.Io

// Positions des widgets personnalisés du bureau (sauvegardées dans widget-positions.json)
Singleton {
    id: root
    property string filePath: Directories.shellConfig + "/widget-positions.json"
    property bool ready: false
    property alias positions: positionsAdapter

    Timer {
        id: writeTimer
        interval: 80
        repeat: false
        onTriggered: positionsFileView.writeAdapter()
    }

    FileView {
        id: positionsFileView
        path: root.filePath
        watchChanges: true
        onFileChanged: positionsFileView.reload()
        onAdapterUpdated: writeTimer.restart()
        onLoaded: root.ready = true
        onLoadFailed: error => {
            if (error === FileViewError.FileNotFound) {
                positionsFileView.writeAdapter();
                root.ready = true;
            }
        }

        adapter: JsonAdapter {
            id: positionsAdapter

            property JsonObject pcStats: JsonObject {
                property real x: 40
                property real y: 80
            }
            property JsonObject music: JsonObject {
                property real x: 40
                property real y: 250
            }
            property JsonObject weatherCard: JsonObject {
                property real x: -1
                property real y: 320
            }
        }
    }
}
