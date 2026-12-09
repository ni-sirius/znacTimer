"""Forward a Windows shortcut launch to the instance owning the database."""

import hashlib
import os
from pathlib import Path

from PySide6.QtNetwork import QLocalServer, QLocalSocket


def _server_name(database):
    path = os.path.normcase(str(Path(database).resolve()))
    return "znactime-reopen-" + hashlib.sha256(os.fsencode(path)).hexdigest()


def listen_for_reopen(database, open_window):
    server = QLocalServer()
    server.setSocketOptions(QLocalServer.UserAccessOption)

    def reopen():
        while server.hasPendingConnections():
            connection = server.nextPendingConnection()
            connection.close()
            connection.deleteLater()
            open_window()

    server.newConnection.connect(reopen)
    server.listen(_server_name(database))
    return server


def request_reopen(database):
    socket = QLocalSocket()
    socket.connectToServer(_server_name(database))
    connected = socket.waitForConnected(500)
    socket.close()
    return connected
