import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Window {
    id: popup
    objectName: "trayPlayer"
    required property var controller
    signal openMainRequested()
    readonly property var ui: controller.state
    readonly property var colors: ui.colors
    property var day: ({})
    readonly property string workState: day.state || "unavailable"
    readonly property bool onMac: Qt.platform.os === "osx"
    property var editTarget: null
    property bool pointsUp: false
    property int arrowX: width / 2
    title: "znacTime"
    flags: Qt.Popup | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint
    color: "transparent"
    width: onMac ? 304 : 320
    height: contents.implicitHeight + 40

    function refresh() {
        day = controller.trayDay()
        if (editTarget && (editTarget.date !== day.date || workState === "closed" || ui.busy))
            editTarget = null
    }
    function finishEdit() {
        if (!editTarget) return true
        let target = editTarget
        editTarget = null
        return editor.text === target.dayType
            || controller.setTrayDayType(target.date, target.revision, editor.text)
    }
    onVisibleChanged: {
        if (visible) refresh()
        else editTarget = null
    }
    Connections {
        target: popup.controller
        enabled: popup.visible
        function onChanged() { popup.refresh() }
        function onTrayDayChanged() { popup.refresh() }
    }
    Shortcut {
        sequence: "Escape"
        enabled: popup.visible
        onActivated: {
            if (popup.editTarget) {
                popup.editTarget = null
                dayType.forceActiveFocus()
            } else popup.hide()
        }
    }

    Rectangle {
        id: pointer
        width: 12
        height: 12
        rotation: 45
        x: popup.arrowX - width / 2
        y: popup.pointsUp ? 3 : popup.height - height - 3
        color: panel.color
        border.color: panel.border.color
    }
    Surface {
        id: panel
        anchors.fill: parent
        anchors.topMargin: popup.pointsUp ? 8 : 0
        anchors.bottomMargin: popup.pointsUp ? 0 : 8
        radius: popup.onMac ? 12 : 9
        colors: popup.colors
        surfaceColor: colors.player.surface
        translucent: popup.onMac
        border.color: popup.colors.player.border
    }
    Rectangle {
        x: popup.arrowX - 6
        y: popup.pointsUp ? panel.y : panel.height - 1
        width: 12
        height: 1
        color: panel.color
    }

    component Caption: Label {
        color: popup.colors.player.muted
        font.pixelSize: 13
    }
    ColumnLayout {
        id: contents
        anchors.fill: panel
        anchors.margins: 16
        spacing: 10
        RowLayout {
            spacing: 7
            ToolButton {
                id: openApp
                objectName: "trayOpenApp"
                Layout.fillWidth: true
                text: popup.title
                Accessible.name: "Open " + text
                padding: 0
                background: null
                contentItem: RowLayout {
                    spacing: 7
                    Image {
                        source: "../../qt/assets/app_icon.png"
                        Layout.preferredWidth: 22
                        Layout.preferredHeight: 22
                    }
                    Label {
                        Layout.fillWidth: true
                        text: openApp.text
                        font.weight: Font.DemiBold
                        color: popup.colors.player.text
                    }
                }
                onClicked: popup.openMainRequested()
            }
            Rectangle {
                width: 8
                height: 8
                radius: 4
                color: popup.workState === "working" ? popup.colors.model.overtime_positive
                     : popup.workState === "paused" ? popup.colors.primary : popup.colors.player.muted
            }
            Caption {
                text: ({working: "Working", paused: "Paused", idle: "Ready",
                        complete: "Complete", closed: "Month closed"})[popup.workState] || "Unavailable"
                ToolTip.visible: statusHover.hovered && !!popup.day.error
                ToolTip.text: popup.day.error || ""
                HoverHandler { id: statusHover }
            }
        }
        Column {
            spacing: 1
            Caption { text: "Time worked" }
            Label {
                objectName: "trayElapsed"
                text: popup.day.worked || "—"
                color: popup.colors.player.text
                font.pixelSize: 36
                font.weight: Font.DemiBold
            }
        }
        RowLayout {
            Layout.fillWidth: true
            spacing: 12
            Column {
                Layout.fillWidth: true
                Layout.preferredWidth: 1
                Caption { text: "Start" }
                Label { text: popup.day.start || "--:--"; color: popup.colors.player.text; font.pixelSize: 18 }
            }
            Column {
                Layout.fillWidth: true
                Layout.preferredWidth: 1
                Caption { text: popup.day.projected ? "Expected end" : "End" }
                Label {
                    text: popup.day.end || "--:--"
                    color: popup.day.projected ? popup.colors.primary : popup.colors.player.text
                    font.pixelSize: 18
                }
            }
        }
        Rectangle { Layout.fillWidth: true; implicitHeight: 1; color: popup.colors.player.border }
        RowLayout {
            Layout.fillWidth: true
            Layout.preferredHeight: 31
            Caption { text: "Day type"; Layout.fillWidth: true }
            AppButton {
                id: dayType
                objectName: "trayDayType"
                visible: !popup.editTarget
                enabled: !!popup.day.date && popup.workState !== "closed" && !popup.ui.busy
                colors: popup.colors
                tone: "badge"
                text: popup.day.dayType || "—"
                icon.source: enabled ? "icons/edit-day.svg" : ""
                icon.width: 14
                icon.height: 14
                LayoutMirroring.enabled: true
                Layout.maximumWidth: popup.width * 0.6
                Layout.preferredHeight: 29
                Accessible.name: "Day type, " + text
                onClicked: {
                    editor.text = popup.day.dayType
                    popup.editTarget = popup.day
                    editor.forceActiveFocus()
                    editor.selectAll()
                }
            }
            AppTextField {
                id: editor
                objectName: "trayDayEditor"
                visible: !!popup.editTarget
                colors: popup.colors
                Layout.preferredWidth: popup.width * 0.6
                Accessible.name: "Today's day type"
                onAccepted: { popup.finishEdit(); dayType.forceActiveFocus() }
                Keys.onTabPressed: { popup.finishEdit(); primary.forceActiveFocus() }
            }
        }
        RowLayout {
            Layout.fillWidth: true
            spacing: 8
            WorkdayButton {
                id: primary
                objectName: "trayPrimary"
                Layout.fillWidth: true
                Layout.preferredWidth: 1
                colors: popup.colors
                dark: popup.ui.dark
                workState: popup.workState
                busy: popup.ui.busy
                onClicked: if (popup.finishEdit()) popup.controller.trayAction(popup.day.date, actionName)
            }
            WorkdayButton {
                objectName: "trayStop"
                Layout.fillWidth: true
                Layout.preferredWidth: 1
                colors: popup.colors
                tone: "stop"
                workState: popup.workState
                busy: popup.ui.busy
                onClicked: if (popup.finishEdit()) popup.controller.trayAction(popup.day.date, actionName)
            }
        }
    }
}
