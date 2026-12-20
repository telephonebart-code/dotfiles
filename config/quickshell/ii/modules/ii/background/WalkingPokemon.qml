import QtQuick

// Un Pokémon animé qui se promène tout en bas du bureau
Item {
    id: root
    property int pokeId: 25
    property real speed: 1.5
    property real areaWidth: 1920
    property real areaHeight: 1080
    property int dir: 1
    width: 200
    height: 200
    x: 100
    y: areaHeight - height

    AnimatedImage {
        id: sprite
        anchors.fill: parent
        fillMode: Image.PreserveAspectFit
        verticalAlignment: Image.AlignBottom
        horizontalAlignment: Image.AlignHCenter
        smooth: false
        playing: true
        mirror: root.dir > 0
        source: Qt.resolvedUrl("../../../assets/pokemon/" + root.pokeId + ".gif")
        transformOrigin: Item.Bottom
        transform: Translate { id: hop; y: 0 }

        // Petit balancement pour donner l'impression de marcher
        SequentialAnimation on rotation {
            loops: Animation.Infinite
            running: true
            NumberAnimation { from: -5; to: 5; duration: 200; easing.type: Easing.InOutSine }
            NumberAnimation { from: 5; to: -5; duration: 200; easing.type: Easing.InOutSine }
        }
    }

    // Petits sauts réguliers
    SequentialAnimation {
        loops: Animation.Infinite
        running: true
        NumberAnimation { target: hop; property: "y"; from: 0; to: -6; duration: 160; easing.type: Easing.OutQuad }
        NumberAnimation { target: hop; property: "y"; from: -6; to: 0; duration: 160; easing.type: Easing.InQuad }
    }

    Timer {
        interval: 40
        running: true
        repeat: true
        onTriggered: {
            let nx = root.x + root.dir * root.speed
            if (nx > root.areaWidth - root.width) {
                nx = root.areaWidth - root.width
                root.dir = -1
            } else if (nx < 0) {
                nx = 0
                root.dir = 1
            }
            root.x = nx
        }
    }
}
