pragma ComponentBehavior: Bound

import QtQuick
import QtQuick.Effects
import Quickshell
import Quickshell.Services.Mpris
import qs.Common
import qs.Services
import qs.Widgets
import qs.DCommon.Widgets
import qs.Modules.Plugins
import "parts"
import "parts/Scene.js" as Scene
import "MediaFormat.js" as MediaFormat

DesktopPluginComponent {
    id: root

    minWidth: 200
    minHeight: 84
    implicitWidth: 380
    implicitHeight: 200

    readonly property real backgroundOpacity: MediaFormat.percent(pluginData.backgroundOpacity, 80)
    readonly property real borderOpacity: MediaFormat.percent(pluginData.borderOpacity, 100)
    readonly property bool rotateThumbnail: pluginData.rotateThumbnail ?? true
    readonly property bool showBackground: pluginData.showWaves ?? true
    readonly property string backgroundStyle: pluginData.backgroundStyle ?? "waves"
    readonly property bool pauseWhenCovered: pluginData.pauseWhenCovered ?? true
    readonly property bool showArtBackdrop: pluginData.showArtBackdrop ?? false
    readonly property bool hideWhenIdle: pluginData.hideWhenIdle ?? true

    readonly property MprisPlayer activePlayer: MprisController.activePlayer
    readonly property bool hasMedia: !!activePlayer && !MprisController.isIdle(activePlayer)
    readonly property bool playing: activePlayer?.playbackState === MprisPlaybackState.Playing
    readonly property real trackLength: MprisController.activePlayerStableLength
    readonly property bool onScreen: visible && (Window.window?.visible ?? false)
    readonly property bool motionAllowed: !SettingsData.reduceMotion && Theme.mediumDuration > 0
    readonly property bool animate: onScreen && playing && motionAllowed && !cover.covered

    readonly property string layout: Scene.layoutFor(width, height)
    readonly property bool strip: layout === "strip"
    readonly property bool tall: layout === "tall"
    // Text and buttons grow with the card, up to a point.
    readonly property real growth: Math.max(1, Math.min(1.6, strip ? 1 : tall ? Math.min(width / 300, height / 380) : Math.min(width / 380, height / 200)))

    WindowCover {
        id: cover
        surface: root.QsWindow.window
        active: root.pauseWhenCovered && root.onScreen && root.playing && !root.lockScreen && !(root.instanceData?.config?.showOnOverlay ?? false)
    }

    // Hiding waits briefly so a player switch or a gap between tracks does not blink the widget.
    readonly property bool wantsHidden: hideWhenIdle && !hasMedia
    property bool hidden: false

    onWantsHiddenChanged: {
        if (wantsHidden) {
            hideDelay.restart();
            return;
        }
        hideDelay.stop();
        hidden = false;
    }
    Component.onCompleted: hidden = wantsHidden

    Timer {
        id: hideDelay
        interval: 650
        onTriggered: root.hidden = root.wantsHidden
    }

    opacity: hidden ? 0 : 1
    visible: opacity > 0

    Behavior on opacity {
        enabled: root.motionAllowed
        NumberAnimation {
            duration: Theme.mediumDuration
            easing.type: Easing.OutCubic
        }
    }

    Rectangle {
        id: card
        anchors.fill: parent
        radius: Theme.cornerRadius
        color: Theme.withAlpha(Theme.hostSurface, root.backgroundOpacity)
        clip: true

        MediaArtBackdrop {
            anchors.fill: parent
            radius: card.radius
            activePlayer: root.activePlayer
            artOpacity: 0.45
            visible: root.showArtBackdrop && root.hasMedia
        }

        // Clipping ignores radius, so the effect needs a mask to follow the rounded corners.
        Item {
            id: effectMask
            anchors.fill: parent
            visible: false
            layer.enabled: effect.visible

            Rectangle {
                anchors.fill: parent
                radius: card.radius
            }
        }

        Loader {
            id: effect
            anchors.fill: parent
            active: root.showBackground && root.hasMedia
            visible: active
            opacity: root.playing ? 1 : 0.35
            sourceComponent: {
                switch (root.backgroundStyle) {
                case "spectrum":
                    return spectrum;
                case "ripples":
                    return ripples;
                case "bubbles":
                    return bubbles;
                case "aurora":
                    return aurora;
                }
                return waves;
            }
            layer.enabled: visible
            layer.effect: MultiEffect {
                maskEnabled: true
                maskSource: effectMask
                maskThresholdMin: 0.5
                maskSpreadAtMin: 1
            }

            Behavior on opacity {
                enabled: root.motionAllowed
                NumberAnimation {
                    duration: Theme.mediumDuration
                }
            }
        }

        Component {
            id: waves
            Waves {
                animate: root.animate
            }
        }

        Component {
            id: spectrum
            Spectrum {
                animate: root.animate
            }
        }

        Component {
            id: ripples
            Ripples {
                animate: root.animate
                origin: thumbnail.visible ? Qt.point(content.x + thumbnail.x + thumbnail.width / 2, content.y + thumbnail.y + thumbnail.height / 2) : Qt.point(width / 2, height / 2)
            }
        }

        Component {
            id: bubbles
            Bubbles {
                animate: root.animate
            }
        }

        Component {
            id: aurora
            Aurora {
                animate: root.animate
            }
        }

        Rectangle {
            anchors.fill: parent
            radius: card.radius
            color: "transparent"
            border.width: 1
            border.color: Theme.withAlpha(Theme.primary, root.borderOpacity * 0.35)
        }
    }

    Column {
        anchors.centerIn: parent
        spacing: Theme.spacingS
        visible: !root.hasMedia

        DIcon {
            anchors.horizontalCenter: parent.horizontalCenter
            name: "music_note"
            size: Theme.iconSizeLarge
            color: Theme.surfaceVariantText
        }

        StyledText {
            anchors.horizontalCenter: parent.horizontalCenter
            text: I18n.trFor("mediaPlayer", "No media playing")
            font.pixelSize: Theme.fontSizeSmall
            color: Theme.surfaceVariantText
        }
    }

    Item {
        id: content
        anchors.fill: parent
        anchors.margins: root.growth > 1.2 ? Theme.spacingL : Theme.spacingM
        visible: root.hasMedia

        readonly property real gap: root.growth > 1.2 ? Theme.spacingL : Theme.spacingM
        // The art takes what the controls leave, and goes away when that is too little.
        readonly property real artSpace: {
            if (root.strip)
                return width < 260 ? 0 : height;
            if (root.tall)
                return Math.min(width, height - panel.height - gap);
            return Math.min(height, width * 0.42);
        }
        readonly property real artSize: artSpace < 48 ? 0 : artSpace
        readonly property real artRoom: artSize > 0 ? artSize + gap : 0

        Rectangle {
            id: thumbnail
            objectName: "thumbnail"
            x: root.tall ? (parent.width - width) / 2 : 0
            y: root.tall ? (parent.height - parent.artRoom - panel.height) / 2 : (parent.height - height) / 2
            width: parent.artSize
            height: width
            visible: width > 0
            radius: Theme.cornerRadiusS
            color: "transparent"
            border.width: 1
            border.color: Theme.withAlpha(Theme.primary, root.borderOpacity)

            MediaArtwork {
                id: artwork
                objectName: "artwork"
                anchors.centerIn: parent
                width: parent.width * (root.tall ? 0.86 : 0.78)
                height: width
                cornerRadius: width / 2
                artUrl: TrackArtService.resolvedArtUrl
                // Rotating a finished texture keeps the round edge smooth.
                layer.enabled: true
                layer.smooth: true

                NumberAnimation on rotation {
                    id: spin
                    from: 0
                    to: 360
                    duration: 20000
                    loops: Animation.Infinite
                    running: root.rotateThumbnail && root.hasMedia
                    paused: running && !root.animate
                    onRunningChanged: {
                        if (!running)
                            artwork.rotation = 0;
                    }
                }
            }
        }

        // Title, buttons and progress. In a strip the buttons sit beside the title.
        Item {
            id: panel
            objectName: "panel"
            x: root.tall ? 0 : parent.artRoom
            y: root.tall ? thumbnail.y + parent.artRoom : (parent.height - height) / 2
            width: parent.width - x
            height: progress.visible ? progress.y + progress.height : transport.y + transport.height

            Column {
                id: titles
                y: root.strip ? (transport.height - height) / 2 : 0
                width: root.strip ? panel.width - transport.width - Theme.spacingS : panel.width
                spacing: root.strip ? 0 : Theme.spacingXS

                StyledText {
                    objectName: "titleLabel"
                    width: parent.width
                    text: MprisController.stableTitle || I18n.trFor("mediaPlayer", "Unknown track")
                    font.pixelSize: root.strip ? Theme.fontSizeMedium : Math.round(Theme.fontSizeLarge * root.growth)
                    font.weight: Font.Bold
                    color: Theme.surfaceText
                    horizontalAlignment: root.tall ? Text.AlignHCenter : Text.AlignLeft
                    elide: Text.ElideRight
                    maximumLineCount: 1
                }

                StyledText {
                    width: parent.width
                    text: MprisController.stableArtist || I18n.trFor("mediaPlayer", "Unknown artist")
                    font.pixelSize: Math.round(Theme.fontSizeSmall * root.growth)
                    color: Theme.surfaceVariantText
                    horizontalAlignment: root.tall ? Text.AlignHCenter : Text.AlignLeft
                    elide: Text.ElideRight
                    maximumLineCount: 1
                }
            }

            Row {
                id: transport
                x: root.strip ? panel.width - width : (panel.width - width) / 2
                y: root.strip ? 0 : titles.height + Theme.spacingS
                spacing: Theme.spacingXS

                readonly property string buttonSize: root.growth >= 1.3 ? "m" : "s"
                readonly property bool playOnly: root.strip && content.width < 300

                DIconButton {
                    objectName: "previousButton"
                    size: transport.buttonSize
                    visible: !transport.playOnly
                    iconName: "skip_previous"
                    iconColor: Theme.primary
                    enabled: !!root.activePlayer?.canGoPrevious || (!!root.activePlayer?.canSeek && root.activePlayer.position > 8)
                    Accessible.name: I18n.trFor("mediaPlayer", "Previous")
                    onClicked: MprisController.previousOrRewind()
                }

                DIconButton {
                    objectName: "playButton"
                    size: transport.buttonSize
                    variant: "filled"
                    iconName: root.playing ? "pause" : "play_arrow"
                    enabled: !!root.activePlayer?.canTogglePlaying
                    Accessible.name: root.playing ? I18n.trFor("mediaPlayer", "Pause") : I18n.trFor("mediaPlayer", "Play")
                    onClicked: root.activePlayer.togglePlaying()
                }

                DIconButton {
                    objectName: "nextButton"
                    size: transport.buttonSize
                    visible: !transport.playOnly
                    iconName: "skip_next"
                    iconColor: Theme.primary
                    enabled: !!root.activePlayer?.canGoNext
                    Accessible.name: I18n.trFor("mediaPlayer", "Next")
                    onClicked: MprisController.next()
                }
            }

            Item {
                id: progress
                y: transport.y + transport.height + (root.strip ? 0 : Theme.spacingXS)
                width: panel.width
                height: times.visible ? times.y + times.height : seekbar.height
                visible: root.trackLength > 0

                DSeekbar {
                    id: seekbar
                    objectName: "seekbar"
                    width: parent.width
                    height: 20
                    activePlayer: root.activePlayer
                    stableLength: root.trackLength
                    // It animates and asks for the position on its own while it is visible.
                    visible: !cover.covered
                }

                // A still copy of the seekbar, in case the window is translucent.
                Item {
                    anchors.fill: seekbar
                    visible: cover.covered

                    Rectangle {
                        anchors.verticalCenter: parent.verticalCenter
                        width: parent.width
                        height: 2
                        color: Theme.withAlpha(Theme.primary, 0.28)
                    }

                    Rectangle {
                        anchors.verticalCenter: parent.verticalCenter
                        width: parent.width * seekbar.value
                        height: 2
                        color: Theme.primary
                    }
                }

                Item {
                    id: times
                    y: seekbar.height + (root.strip ? 0 : Theme.spacingXS)
                    width: parent.width
                    height: elapsed.implicitHeight
                    visible: !root.strip || content.height >= transport.height + y + height

                    StyledText {
                        id: elapsed
                        objectName: "elapsedLabel"
                        anchors.left: parent.left
                        text: MediaFormat.formatTime(seekbar.value * root.trackLength)
                        font.pixelSize: Theme.fontSizeSmall
                        font.features: {
                            "tnum": 1
                        }
                        color: Theme.surfaceVariantText
                    }

                    StyledText {
                        objectName: "lengthLabel"
                        anchors.right: parent.right
                        text: MediaFormat.formatTime(root.trackLength)
                        font.pixelSize: Theme.fontSizeSmall
                        font.features: {
                            "tnum": 1
                        }
                        color: Theme.surfaceVariantText
                    }
                }
            }
        }
    }
}
