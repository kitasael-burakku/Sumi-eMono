// Sumi-eMono in Qt Quick (Qt 6). Run with: qml6 SumiEMono.qml
// Copyright (c) 2026 kitasa-elburakku. SPDX-License-Identifier: MIT
import QtQuick

Rectangle {
    width: 640; height: 360
    color: "#1e1e1e"

    Column {
        anchors.fill: parent
        anchors.margins: 16
        spacing: 8

        // Static faces: choose the weight with font.weight.
        Repeater {
            model: [Font.Light, Font.Normal, Font.Medium, Font.DemiBold, Font.Bold]
            Text {
                required property int modelData
                color: "#e6e6e6"
                font.family: "Sumi-eMono"
                font.weight: modelData
                font.pointSize: 11
                text: "Terminal ~> kitty   x >= 0 && y != 1   0 O o 1 I l"
            }
        }

        // Variable font: any wght value between 300 and 700 (Qt 6.7 or later).
        Text {
            color: "#e6e6e6"
            font.family: "Sumi-eMono"
            font.pointSize: 11
            font.variableAxes: { "wght": 537 }
            text: "wght 537 ~> <~> ==> |>"
        }

        // Ligatures off: disable the calt feature (Qt 6.6 or later).
        Text {
            color: "#e6e6e6"
            font.family: "Sumi-eMono"
            font.pointSize: 11
            font.features: { "calt": 0 }
            text: "calt 0  ~> <~> ==> |>"
        }
    }
}
