import QtQuick
import qs.modules.common

// Affiche un Pokémon animé à partir d'une planche d'images fixes.
// Même apparence et même vitesse que le GIF d'origine, synchronisé sur
// l'horloge commune des Pokémon.
Item {
    id: root
    property int pokeId: 25
    property bool playing: true
    property bool smooth: true
    property bool mirror: false
    property int horizontalAlignment: Image.AlignHCenter
    property int verticalAlignment: Image.AlignVCenter
    property int currentFrame: 0
    property real elapsedInFrame: 0
    property bool ready: false

    readonly property var sheetInfo: ({
        6: { width: 87, height: 89, runs: [[200, 1], [100, 71]] },
        25: { width: 50, height: 46, runs: [[200, 1], [100, 53], [200, 1], [100, 3]] },
        249: { width: 153, height: 94, runs: [[100, 60]] },
        384: {
            width: 110, height: 98,
            runs: [[60, 16], [120, 1], [60, 14], [120, 1], [60, 25], [120, 1], [60, 7], [120, 1], [60, 7], [120, 1]]
        }
    })
    readonly property var info: root.sheetInfo[root.pokeId] || root.sheetInfo[25]
    readonly property int frameWidth: root.info.width
    readonly property int frameHeight: root.info.height
    readonly property var frameDelays: root.buildDelays(root.info.runs)
    readonly property int frameCount: root.frameDelays.length

    readonly property real frameScale: Math.min(root.width / Math.max(1, root.frameWidth), root.height / Math.max(1, root.frameHeight))
    readonly property real drawWidth: root.frameWidth * root.frameScale
    readonly property real drawHeight: root.frameHeight * root.frameScale
    readonly property real offsetX: {
        if (root.horizontalAlignment === Image.AlignLeft) return 0
        if (root.horizontalAlignment === Image.AlignRight) return root.width - root.drawWidth
        return (root.width - root.drawWidth) / 2
    }
    readonly property real offsetY: {
        if (root.verticalAlignment === Image.AlignTop) return 0
        if (root.verticalAlignment === Image.AlignBottom) return root.height - root.drawHeight
        return (root.height - root.drawHeight) / 2
    }

    implicitWidth: root.frameWidth
    implicitHeight: root.frameHeight

    property int clockTick: PokemonClock.tick
    onClockTickChanged: root.advanceClock(PokemonClock.interval)

    function buildDelays(runs) {
        let out = []
        for (let i = 0; i < runs.length; i++) {
            const ms = runs[i][0] + 0
            const count = runs[i][1] + 0
            for (let j = 0; j < count; j++) out.push(ms)
        }
        return out
    }

    function advanceClock(dt) {
        if (!root.playing || !root.ready || root.frameCount === 0) return
        root.elapsedInFrame += dt
        let guard = 0
        while (root.elapsedInFrame >= root.frameDelays[root.currentFrame] && guard < root.frameCount) {
            root.elapsedInFrame -= root.frameDelays[root.currentFrame]
            root.currentFrame = (root.currentFrame + 1) % root.frameCount
            guard++
        }
    }

    onPokeIdChanged: {
        root.currentFrame = 0
        root.elapsedInFrame = 0
    }
    Component.onCompleted: {
        root.ready = true
        root.currentFrame = 0
        root.elapsedInFrame = 0
    }

    Item {
        x: root.offsetX
        y: root.offsetY
        width: root.drawWidth
        height: root.drawHeight
        clip: true

        Image {
            width: root.drawWidth
            height: root.drawHeight * root.frameCount
            y: -root.currentFrame * root.drawHeight
            source: Qt.resolvedUrl("../../../assets/pokemon/sheets/" + root.pokeId + ".png")
            smooth: root.smooth
            mirror: root.mirror
            cache: true
        }
    }
}
