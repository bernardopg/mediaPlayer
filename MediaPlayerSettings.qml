import QtQuick
import qs.Common
import qs.DCommon.Widgets
import qs.Modules.Plugins

PluginSettings {
    id: root
    pluginId: "mediaPlayer"

    // The settings must stay direct children of the page, because PluginSettings
    // only reloads those. So a section is a heading, not a container.
    component Section: Column {
        id: section

        property string text
        property bool first: false

        width: parent?.width ?? 0
        spacing: Theme.spacingM
        topPadding: first ? 0 : Theme.spacingXS

        Rectangle {
            visible: !section.first
            width: parent.width
            height: 1
            color: Theme.withAlpha(Theme.outline, 0.3)
        }

        StyledText {
            width: parent.width
            text: section.text
            font.pixelSize: Theme.fontSizeMedium
            font.weight: Theme.fontWeightMedium
            color: Theme.primary
            wrapMode: Text.WordWrap
            Accessible.role: Accessible.Heading
            Accessible.name: text
        }
    }

    Section {
        first: true
        text: I18n.trFor("mediaPlayer", "Appearance")
    }

    SliderSetting {
        settingKey: "backgroundOpacity"
        label: I18n.trFor("mediaPlayer", "Background opacity: %1%").arg(value)
        description: I18n.trFor("mediaPlayer", "The card behind the player")
        defaultValue: 80
        minimum: 0
        maximum: 100
        unit: "%"
    }

    SliderSetting {
        settingKey: "borderOpacity"
        label: I18n.trFor("mediaPlayer", "Border opacity: %1%").arg(value)
        description: I18n.trFor("mediaPlayer", "The frame around the album art and the outline of the card")
        defaultValue: 100
        minimum: 0
        maximum: 100
        unit: "%"
    }

    ToggleSetting {
        settingKey: "showArtBackdrop"
        label: I18n.trFor("mediaPlayer", "Album art backdrop")
        description: I18n.trFor("mediaPlayer", "Use a blurred copy of the album art as the background")
        defaultValue: false
    }

    Section {
        text: I18n.trFor("mediaPlayer", "Motion")
    }

    ToggleSetting {
        settingKey: "rotateThumbnail"
        label: I18n.trFor("mediaPlayer", "Rotate album art")
        description: I18n.trFor("mediaPlayer", "Spin the album art while media is playing")
        defaultValue: true
    }

    // The key is older than the other styles.
    ToggleSetting {
        id: background
        settingKey: "showWaves"
        label: I18n.trFor("mediaPlayer", "Animated background")
        description: I18n.trFor("mediaPlayer", "Draw an animation behind the controls while media is playing")
        defaultValue: true
    }

    SelectionSetting {
        settingKey: "backgroundStyle"
        label: I18n.trFor("mediaPlayer", "Background style")
        description: I18n.trFor("mediaPlayer", "The spectrum follows the sound when cava is installed")
        visible: background.value
        defaultValue: "waves"
        options: [
            {
                "label": I18n.trFor("mediaPlayer", "Waves"),
                "value": "waves"
            },
            {
                "label": I18n.trFor("mediaPlayer", "Spectrum"),
                "value": "spectrum"
            },
            {
                "label": I18n.trFor("mediaPlayer", "Ripples"),
                "value": "ripples"
            },
            {
                "label": I18n.trFor("mediaPlayer", "Bubbles"),
                "value": "bubbles"
            },
            {
                "label": I18n.trFor("mediaPlayer", "Aurora"),
                "value": "aurora"
            }
        ]
    }

    ToggleSetting {
        settingKey: "pauseWhenCovered"
        label: I18n.trFor("mediaPlayer", "Pause behind windows")
        description: I18n.trFor("mediaPlayer", "Stop the animations while a window covers the widget, to save power")
        defaultValue: true
    }

    Section {
        text: I18n.trFor("mediaPlayer", "Behavior")
    }

    ToggleSetting {
        settingKey: "hideWhenIdle"
        label: I18n.trFor("mediaPlayer", "Hide when idle")
        description: I18n.trFor("mediaPlayer", "Hide the widget when no media is playing")
        defaultValue: true
    }
}
