import QtQuick
import qs.modules.common
import qs.modules.common.widgets

// Un Pokémon animé qui se promène tout en bas du bureau
Item {
    id: root
    property int pokeId: 25
    property real speed: 1.5
    property real areaWidth: 1920
    property real areaHeight: 1080
    property int dir: 1
    property real elapsed: 0
    // Position horizontale sur l'écran ; la fenêtre de 200 px suit cette valeur,
    // tandis que le sprite reste à l'intérieur de la fenêtre (x local = 0).
    property real screenX: 100
    width: 200
    height: 200
    x: 0
    y: areaHeight - height

    PokemonGif {
        id: sprite
        anchors.fill: parent
        verticalAlignment: Image.AlignBottom
        horizontalAlignment: Image.AlignHCenter
        smooth: false
        playing: true
        pokeId: root.pokeId
        mirror: root.dir > 0
        transformOrigin: Item.Bottom
        transform: Translate { id: hop; y: 0 }
    }

    property int clockTick: PokemonClock.tick
    onClockTickChanged: root.step(PokemonClock.interval)

    function step(dt) {
        root.elapsed += dt
        let nx = root.screenX + root.dir * root.speed * (dt / 40)
        if (nx > root.areaWidth - root.width) {
            nx = root.areaWidth - root.width
            root.dir = -1
        } else if (nx < 0) {
            nx = 0
            root.dir = 1
        }
        root.screenX = nx
        sprite.rotation = 5 * Math.sin(2 * Math.PI * root.elapsed / 400 - Math.PI / 2)
        const t = root.elapsed % 320
        if (t < 160) {
            const p = t / 160
            hop.y = -6 * (1 - (1 - p) * (1 - p))
        } else {
            const p = (t - 160) / 160
            hop.y = -6 + 6 * p * p
        }
    }

    Component.onCompleted: {
        sprite.rotation = -5
        hop.y = 0
    }
}
