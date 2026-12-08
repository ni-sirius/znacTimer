"""Notice menu-bar clicks that AppKit delivers to another status item."""

import ctypes

from PySide6.QtCore import QTimer
from PySide6.QtGui import QCursor, QGuiApplication


def watch_menu_bar(player, icon):
    # Status items can handle a click without changing the active application
    # or forwarding a Qt mouse event. Quartz counts even a short down/up pair.
    quartz = ctypes.CDLL("/System/Library/Frameworks/CoreGraphics.framework/CoreGraphics")
    event_count = quartz.CGEventSourceCounterForEventType
    event_count.argtypes = [ctypes.c_int32, ctypes.c_uint32]
    event_count.restype = ctypes.c_uint32

    def mouse_presses():
        # Combined session state, left/right/other mouse down.
        return tuple(event_count(0, event_type) for event_type in (1, 3, 25))

    last_press = None
    timer = QTimer(player)
    timer.setInterval(50)

    def check():
        nonlocal last_press
        presses = mouse_presses()
        if presses == last_press:
            return
        last_press = presses
        point = QCursor.pos()
        screen = QGuiApplication.screenAt(point)
        anchor = icon.geometry()
        if not screen or anchor.contains(point) or player.geometry().contains(point):
            return
        # An automatically hidden menu bar need not reserve any screen space.
        bar_bottom = max(screen.availableGeometry().top(), screen.geometry().top() + anchor.height())
        if point.y() < bar_bottom:
            player.hide()

    def visibility_changed(visible):
        nonlocal last_press
        if visible:
            last_press = mouse_presses()
            timer.start()
        else:
            timer.stop()

    timer.timeout.connect(check)
    player.visibleChanged.connect(visibility_changed)
    visibility_changed(player.isVisible())
