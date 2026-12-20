import QtQuick
import Quickshell
import Quickshell.Wayland
import Quickshell.Hyprland
import qs
import qs.services
import qs.modules.common
import qs.modules.ii.background

// Petites fenêtres séparées pour les Pokémon animés.
// Ils gardent la même apparence et les mêmes animations, mais seul leur
// carré de 200x200 est redessiné au lieu de tout le fond d'écran.
Scope {
    component PokemonWindow: PanelWindow {
        id: win
        required property var modelData
        property int pokeId: 25
        property real speed: 1.5
        property int startDir: 1
        property int startX: 100

        // Même condition de visibilité que le fond d'écran (masqué en plein écran)
        property HyprlandMonitor monitor: Hyprland.monitorFor(modelData)
        property list<HyprlandWorkspace> workspacesForMonitor: Hyprland.workspaces.values.filter(workspace => workspace.monitor && workspace.monitor.name == monitor?.name)
        property var activeWorkspaceWithFullscreen: workspacesForMonitor.filter(workspace => ((workspace.toplevels.values.filter(window => window.wayland?.fullscreen)[0] != undefined) && workspace.active))[0]

        screen: modelData
        visible: !GlobalStates.screenLocked && ((activeWorkspaceWithFullscreen == undefined) || !Config?.options.background.hideWhenFullscreen)
        color: "transparent"
        exclusionMode: ExclusionMode.Ignore
        WlrLayershell.layer: WlrLayer.Bottom
        WlrLayershell.namespace: "quickshell:pokemon"
        anchors {
            bottom: true
            left: true
        }
        implicitWidth: 200
        implicitHeight: 200
        margins {
            left: Math.round(walker.screenX)
            bottom: 0
        }

        WalkingPokemon {
            id: walker
            pokeId: win.pokeId
            speed: win.speed
            dir: win.startDir
            screenX: win.startX
            x: 0
            y: 0
            width: 200
            height: 200
            areaWidth: win.screen.width
            areaHeight: win.height // y = areaHeight - height = 0 dans cette petite fenêtre
        }
    }

    Variants {
        model: Quickshell.screens
        PokemonWindow { pokeId: 249; speed: 1.4; startX: 300 }
    }

    Variants {
        model: Quickshell.screens
        PokemonWindow { pokeId: 384; speed: 0.9; startX: 900; startDir: -1 }
    }
}
