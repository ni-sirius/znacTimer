import QtQuick

AppButton {
    required property string workState
    required property bool busy
    readonly property string actionName: tone === "stop" ? "stop"
        : ({ working: "pause", paused: "resume", complete: "reopen" })[workState] || "start"
    tone: "primary"
    text: ({ start: "Start day", pause: "Pause", resume: "Resume",
             reopen: "Reopen day", stop: "Stop day" })[actionName]
    icon.source: "icons/workday-" + actionName + ".svg"
    enabled: !busy && (workState === "working" || workState === "paused"
                       || (workState === "idle" && tone !== "stop"))
}
