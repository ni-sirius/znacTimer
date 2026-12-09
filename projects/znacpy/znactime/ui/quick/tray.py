"""Own the native status icon and position its QML player on the icon's screen."""

from time import monotonic

from PySide6.QtCore import QCoreApplication, QEvent, QObject, QPoint, QRect, QSize, Qt, QUrl, Signal, Slot
from PySide6.QtGui import QCursor, QGuiApplication, QIcon
from PySide6.QtWidgets import QMenu, QSystemTrayIcon

from znactime.config import APP_NAME


def popover_position(anchor, available, size):
    below = anchor.center().y() < available.center().y()
    x = anchor.center().x() - size.width() // 2
    y = anchor.bottom() + 1 if below else anchor.top() - size.height()
    x = max(available.left(), min(x, available.right() + 1 - size.width()))
    y = max(available.top(), min(y, available.bottom() + 1 - size.height()))
    return QPoint(x, y), below


class WorkdayTray(QObject):
    nativeMenuRequested = Signal()

    def __init__(self, engine, controller, main_window, qml_directory, app_icon):
        super().__init__(engine)
        self.engine = engine
        self.controller = controller
        self.main_window = main_window
        self.source = QUrl.fromLocalFile(str(qml_directory / "TrayPlayer.qml"))
        self.window = None
        self._dismissed_at_icon = None
        self._anchor = QRect()
        self._application_state = QGuiApplication.applicationState()
        self._original_quit_on_close = QGuiApplication.quitOnLastWindowClosed()
        icon = QIcon(str(app_icon))
        if QGuiApplication.platformName() == "cocoa":
            icon = QIcon(str(qml_directory / "icons" / "tray-clock.svg"))
            icon.setIsMask(True)
        self.icon = QSystemTrayIcon(icon, self)
        self.icon.setToolTip(APP_NAME)
        self.menu = QMenu()
        self.menu.addAction(f"Open {APP_NAME}", self.open_main_window)
        self.menu.addSeparator()
        self.menu.addAction("Exit", self.exitApplication)
        self.menu.aboutToShow.connect(self._hide_player)
        # Cocoa opens an assigned status-item menu on left click as well.
        # There we show the menu only for Qt's secondary-click notification.
        if QGuiApplication.platformName() == "windows":
            self.icon.setContextMenu(self.menu)
        if QGuiApplication.platformName() == "cocoa":
            QGuiApplication.instance().applicationStateChanged.connect(self._application_state_changed)
        self.icon.activated.connect(self.activate)
        main_window.installEventFilter(self)
        main_window.visibleChanged.connect(self._main_visibility_changed)
        controller.confirmation.connect(self._surface_dialog)
        controller.notification.connect(self._surface_dialog)

    def show(self):
        if QGuiApplication.platformName() in ("windows", "cocoa"):
            self.icon.show()

    @Slot(result=bool)
    def keepRunningOnClose(self):
        available = self.icon.isVisible() and QSystemTrayIcon.isSystemTrayAvailable()
        QGuiApplication.setQuitOnLastWindowClosed(self._original_quit_on_close and not available)
        return available

    @Slot()
    def exitApplication(self):
        self._hide_player()
        self.main_window.hide()
        self.icon.hide()
        # The entrypoint joins background work and releases SQLite and its
        # single-instance lock after the event loop returns.
        QCoreApplication.exit(0)

    def activate(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.Context and self.icon.contextMenu() is None:
            self._hide_player()
            if QGuiApplication.platformName() == "cocoa":
                self.nativeMenuRequested.emit()
            else:
                self.menu.popup(QCursor.pos())
            return
        if reason != QSystemTrayIcon.ActivationReason.Trigger:
            return
        if self.window is not None and self.window.isVisible():
            self.window.hide()
            return
        # A click on a taskbar icon can deactivate the tool window before
        # the shell delivers the very same click to QSystemTrayIcon.
        dismissed = self._dismissed_at_icon
        self._dismissed_at_icon = None
        double_click_seconds = QGuiApplication.styleHints().mouseDoubleClickInterval() / 1000
        if dismissed is not None and monotonic() - dismissed < double_click_seconds:
            return
        if QGuiApplication.modalWindow() is not None:
            self.open_main_window()
            return
        if self.window is None:
            self.engine.setInitialProperties({"controller": self.controller})
            self.engine.load(self.source)
            self.window = next((root for root in self.engine.rootObjects() if root.objectName() == "trayPlayer"), None)
            if self.window is None:
                self.controller.notification.emit("Cannot open workday player", "The workday player interface could not be loaded.")
                return
            self.window.activeChanged.connect(self._focus_changed)
            self.window.installEventFilter(self)
            self.window.openMainRequested.connect(self.open_main_window)
            if QGuiApplication.platformName() == "cocoa":
                from znactime.ui.quick.macos_menu_bar import watch_menu_bar

                watch_menu_bar(self.window, self.icon)

        anchor = self.icon.geometry()
        screen = QGuiApplication.screenAt(anchor.center()) if anchor.isValid() else None
        if screen is None:
            anchor = QRect(QCursor.pos(), QSize(1, 1))
            screen = QGuiApplication.screenAt(anchor.center()) or self.main_window.screen()
        self._anchor = anchor
        self.window.setScreen(screen)
        pos, below = popover_position(anchor, screen.availableGeometry(), self.window.size())
        self.window.setProperty("pointsUp", below)
        self.window.setProperty("arrowX", max(16, min(self.window.width() - 16, anchor.center().x() - pos.x())))
        self.window.setPosition(pos)
        self.window.show()
        self.window.raise_()
        self.window.requestActivate()

    def eventFilter(self, watched, event):
        if event.type() in (QEvent.Type.Expose, QEvent.Type.Hide, QEvent.Type.WindowStateChange):
            self.controller.set_clock_visible(any(
                window is not None and window.isVisible() and window.isExposed()
                and not (window.windowStates() & Qt.WindowMinimized)
                for window in (self.main_window, self.window)
            ))
        if (watched is self.window and event.type() == QEvent.Type.MouseButtonPress
                and not self.window.geometry().contains(event.globalPosition().toPoint())):
            if self._anchor.contains(event.globalPosition().toPoint()):
                self._dismissed_at_icon = monotonic()
            self._hide_player()
            return True
        return super().eventFilter(watched, event)

    def _application_state_changed(self, state):
        # Cocoa also sends ApplicationActive when the Dock icon is clicked
        # while the application is already active.
        was_active = self._application_state == Qt.ApplicationActive
        self._application_state = state
        if (state == Qt.ApplicationActive and not self.main_window.isVisible()
                and (was_active or not (self.window and self.window.isVisible()))):
            self.open_main_window()

    def _focus_changed(self):
        if self.window.isVisible() and not self.window.isActive():
            if self._anchor.contains(QCursor.pos()):
                self._dismissed_at_icon = monotonic()
            self.window.hide()

    def _main_visibility_changed(self, visible):
        if not visible:
            self._hide_player()

    def _hide_player(self):
        if self.window is not None:
            self.window.hide()

    def _surface_dialog(self):
        if self.window is not None and self.window.isVisible():
            self.open_main_window()

    @Slot()
    def open_main_window(self):
        self._hide_player()
        if self.main_window.windowStates() & Qt.WindowMinimized:
            self.main_window.setWindowStates(self.main_window.windowStates() & ~Qt.WindowMinimized)
        self.main_window.setVisible(True)
        target = QGuiApplication.modalWindow() or self.main_window
        target.raise_()
        target.requestActivate()

    def shutdown(self):
        self.main_window.removeEventFilter(self)
        if QGuiApplication.platformName() == "cocoa":
            QGuiApplication.instance().applicationStateChanged.disconnect(self._application_state_changed)
        self.icon.hide()
        self.icon.setContextMenu(None)
        self.menu.close()
        self.menu = None
        QGuiApplication.setQuitOnLastWindowClosed(self._original_quit_on_close)
        if self.window is not None:
            self.window.removeEventFilter(self)
            self.window.activeChanged.disconnect(self._focus_changed)
            self.window.hide()
            self.window = None
