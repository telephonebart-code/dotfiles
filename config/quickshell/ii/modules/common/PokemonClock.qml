pragma Singleton
import QtQuick
import Quickshell

// Horloge commune aux Pokémon animés.
// Tous les sprites se mettent à jour sur le même tick pour que le
// compositeur ne redessine qu'une fois par tick.
Singleton {
    id: root
    property int interval: 100
    property real now: 0
    property int tick: 0

    Timer {
        interval: root.interval
        running: true
        repeat: true
        onTriggered: {
            root.now += root.interval
            root.tick++
        }
    }
}
