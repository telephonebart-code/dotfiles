import QtQuick
import QtQuick.Layouts
import Quickshell.Io
import qs.modules.common
import qs.modules.common.widgets

// Carte météo adaptée de l'extension « Météo du jour » (données Open-Meteo, sans clé d'API)
Item {
    id: root
    property color accent: Appearance.colors.colPrimary
    property color dimColor: Appearance.colors.colOutline
    property string city: "Paris"
    property real lat: 48.8566
    property real lon: 2.3522

    property var weatherData: null
    property var hours: []
    property real hMin: 0
    property real hMax: 1
    width: 300
    height: 390
    readonly property bool hasSavedPos: WidgetPositions.positions.weatherCard.x >= 0
    property real targetX: hasSavedPos ? WidgetPositions.positions.weatherCard.x : ((parent ? parent.width : 0) - width - 40)
    property real targetY: WidgetPositions.positions.weatherCard.y
    x: targetX
    y: targetY

    readonly property var dayNames: ["dim.", "lun.", "mar.", "mer.", "jeu.", "ven.", "sam."]

    // Code météo (WMO) -> [texte, icône]
    function describe(code, isDay) {
        if (code === 0) return ["Ciel dégagé", isDay ? "sunny" : "bedtime"]
        if (code === 1) return ["Plutôt dégagé", isDay ? "partly_cloudy_day" : "partly_cloudy_night"]
        if (code === 2) return ["Partiellement nuageux", isDay ? "partly_cloudy_day" : "partly_cloudy_night"]
        if (code === 3) return ["Couvert", "cloud"]
        if (code === 45 || code === 48) return ["Brouillard", "foggy"]
        if (code >= 51 && code <= 57) return ["Bruine", "rainy"]
        if (code >= 61 && code <= 67) return ["Pluie", "rainy"]
        if (code >= 71 && code <= 77) return ["Neige", "weather_snowy"]
        if (code >= 80 && code <= 82) return ["Averses", "rainy"]
        if (code === 85 || code === 86) return ["Averses de neige", "weather_snowy"]
        if (code >= 95) return ["Orage", "thunderstorm"]
        return ["Conditions inconnues", "cloud"]
    }

    function refresh() {
        const w = root.weatherData
        if (!w) return
        const from = w.current.time.slice(0, 13) + ":00"
        let start = w.hourly.time.findIndex(t => t >= from)
        if (start < 0) start = 0
        const list = []
        for (let k = 0; k < 8; k++) {
            const i = start + k * 3
            if (i >= w.hourly.time.length) break
            list.push({ h: w.hourly.time[i].slice(11, 13) + "h", t: Math.round(w.hourly.temperature_2m[i]) })
        }
        root.hMin = Math.min(...list.map(e => e.t))
        root.hMax = Math.max(...list.map(e => e.t))
        root.hours = list
    }

    readonly property var cur: weatherData ? weatherData.current : null
    readonly property var desc: cur ? describe(cur.weather_code, cur.is_day === 1) : ["Chargement…", "cloud"]

    Rectangle {
        anchors.fill: parent
        radius: 24
        color: "#CC000000"
        border.width: 1
        border.color: root.accent
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 18
        spacing: 8

        Text {
            text: root.city
            color: root.accent
            font.pixelSize: 14
            font.bold: true
        }

        RowLayout {
            Layout.fillWidth: true
            Text {
                text: root.cur ? Math.round(root.cur.temperature_2m) + "°" : "--°"
                color: "white"
                font.pixelSize: 54
                font.bold: true
            }
            Item { Layout.fillWidth: true }
            MaterialSymbol {
                text: root.desc[1]
                iconSize: 52
                color: root.accent
            }
        }

        Text {
            text: root.desc[0]
            color: "white"
            font.pixelSize: 14
        }

        RowLayout {
            Layout.fillWidth: true
            Layout.topMargin: 2
            Repeater {
                model: [
                    { k: "Ressenti", v: root.cur ? Math.round(root.cur.apparent_temperature) + "°" : "--" },
                    { k: "Humidité", v: root.cur ? Math.round(root.cur.relative_humidity_2m) + " %" : "--" },
                    { k: "Vent", v: root.cur ? Math.round(root.cur.wind_speed_10m) + " km/h" : "--" }
                ]
                delegate: ColumnLayout {
                    id: fact
                    required property var modelData
                    Layout.fillWidth: true
                    spacing: 0
                    Text { text: fact.modelData.k; color: root.dimColor; font.pixelSize: 11 }
                    Text { text: fact.modelData.v; color: "white"; font.pixelSize: 14; font.bold: true }
                }
            }
        }

        Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 1; color: Appearance.colors.colPrimaryContainer }

        Text { text: "Prochaines 24 h"; color: root.dimColor; font.pixelSize: 11 }

        RowLayout {
            Layout.fillWidth: true
            Layout.preferredHeight: 78
            spacing: 0
            Repeater {
                model: root.hours
                delegate: ColumnLayout {
                    id: hcol
                    required property var modelData
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    spacing: 2
                    Text {
                        Layout.alignment: Qt.AlignHCenter
                        text: hcol.modelData.t + "°"
                        color: root.accent
                        font.pixelSize: 11
                        font.bold: true
                    }
                    Item {
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        Rectangle {
                            anchors.horizontalCenter: parent.horizontalCenter
                            anchors.bottom: parent.bottom
                            width: 10
                            radius: 5
                            color: root.accent
                            height: 8 + (root.hMax > root.hMin
                                ? (hcol.modelData.t - root.hMin) / (root.hMax - root.hMin) * (parent.height - 8)
                                : 0)
                        }
                    }
                    Text {
                        Layout.alignment: Qt.AlignHCenter
                        text: hcol.modelData.h
                        color: root.dimColor
                        font.pixelSize: 10
                    }
                }
            }
        }

        Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 1; color: Appearance.colors.colPrimaryContainer }

        Repeater {
            model: root.weatherData ? 5 : 0
            delegate: RowLayout {
                id: drow
                required property int index
                readonly property int di: index + 1
                Layout.fillWidth: true
                spacing: 8

                Text {
                    Layout.preferredWidth: 42
                    text: root.dayNames[new Date(root.weatherData.daily.time[drow.di] + "T12:00:00").getDay()]
                    color: "white"
                    font.pixelSize: 13
                }
                MaterialSymbol {
                    text: root.describe(root.weatherData.daily.weather_code[drow.di], true)[1]
                    iconSize: 20
                    color: root.accent
                }
                Text {
                    text: root.weatherData.daily.precipitation_probability_max[drow.di]
                        ? root.weatherData.daily.precipitation_probability_max[drow.di] + " %" : ""
                    color: root.dimColor
                    font.pixelSize: 11
                }
                Item { Layout.fillWidth: true }
                Text {
                    text: Math.round(root.weatherData.daily.temperature_2m_min[drow.di]) + "°"
                    color: root.dimColor
                    font.pixelSize: 13
                }
                Text {
                    text: Math.round(root.weatherData.daily.temperature_2m_max[drow.di]) + "°"
                    color: "white"
                    font.pixelSize: 13
                    font.bold: true
                }
            }
        }

        Item { Layout.fillHeight: true }
    }

    // Récupération des données Open-Meteo toutes les 30 minutes
    Process {
        id: fetchProc
        command: ["curl", "-s", "--max-time", "15",
            "https://api.open-meteo.com/v1/forecast?latitude=" + root.lat + "&longitude=" + root.lon
            + "&current=temperature_2m,apparent_temperature,relative_humidity_2m,weather_code,wind_speed_10m,is_day"
            + "&hourly=temperature_2m"
            + "&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max"
            + "&timezone=auto&forecast_days=6&wind_speed_unit=kmh"]
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    const parsed = JSON.parse(text)
                    if (parsed && parsed.current) {
                        root.weatherData = parsed
                        root.refresh()
                    }
                } catch (e) {
                    // Hors ligne : on garde les dernières données
                }
            }
        }
    }

    Timer {
        interval: 1800000
        running: true
        repeat: true
        triggeredOnStart: true
        onTriggered: {
            if (!fetchProc.running) fetchProc.running = true
        }
    }

    // On peut déplacer la carte avec la souris
    MouseArea {
        anchors.fill: parent
        drag.target: root
        cursorShape: containsPress ? Qt.ClosedHandCursor : Qt.OpenHandCursor
        onReleased: {
            root.targetX = root.x
            root.targetY = root.y
            WidgetPositions.positions.weatherCard.x = root.targetX
            WidgetPositions.positions.weatherCard.y = root.targetY
        }
    }
}
