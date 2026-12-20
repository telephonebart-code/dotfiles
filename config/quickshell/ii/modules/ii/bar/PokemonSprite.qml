import QtQuick
import qs.modules.common.widgets

Item {
    id: root
    // Numéros Pokédex : 6 Dracaufeu, 25 Pikachu, 249 Lugia, 384 Rayquaza
    property var ids: [6, 25, 249, 384]
    property int index: 0
    implicitWidth: 44
    implicitHeight: 34

    PokemonGif {
        anchors.centerIn: parent
        width: 40
        height: 30
        smooth: false
        playing: true
        pokeId: root.ids[root.index]
    }

    // Un clic sur le sprite passe au Pokémon suivant
    MouseArea {
        anchors.fill: parent
        cursorShape: Qt.PointingHandCursor
        onClicked: root.index = (root.index + 1) % root.ids.length
    }
}
