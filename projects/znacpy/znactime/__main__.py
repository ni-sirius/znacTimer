import ctypes
import sys

from znactime.config import APP_NAME, ORGANIZATION_NAME
from znactime.storage.errors import ApplicationAlreadyRunning
from znactime.storage.sqlite.bootstrap import application_lock
from znactime.ui.qt import QApplication, QIcon, QMessageBox, QSettings
from znactime.ui.quick.app import APP_ICON_PATH, TimeTrackerApp
from znactime.ui.qt.first_launch import database_path, open_or_initialize_repository
from znactime.ui.qt.settings import load_work_schedule_settings


APP_USER_MODEL_ID = f"{APP_NAME.casefold()}.desktop"
STARTUP_SPLASH_OPTION = "--startup-splash"


def _set_windows_app_user_model_id():
    if sys.platform != "win32":
        return False
    try:
        result = ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
            APP_USER_MODEL_ID
        )
    except (AttributeError, OSError):
        return False
    return result == 0


def _show_already_running_dialog():
    dialog = QMessageBox()
    dialog.setWindowTitle("znacTime is already running")
    dialog.setIcon(QMessageBox.Icon.Information)
    dialog.setText(
        "znacTime is already using this database. Right-click its tray or menu bar "
        "icon and choose Open znacTime to return to the window, or Exit to quit."
    )
    exit_button = dialog.addButton(
        "Exit application",
        QMessageBox.ButtonRole.RejectRole,
    )
    dialog.setDefaultButton(exit_button)
    dialog.setEscapeButton(exit_button)
    dialog.exec()


def application_settings():
    """Return the stable settings namespace used by existing installations."""
    return QSettings(APP_NAME, APP_NAME)


def _macos_bundle_supplies_icon():
    # A runtime Dock icon replaces the bundle's native one with the flat PNG.
    return sys.platform == "darwin" and getattr(sys, "frozen", False)


def main(argv=None, *, database=None, settings=None):
    runtime_arguments = sys.argv[1:] if argv is None else list(argv)
    quit_on_close = "--dev" in runtime_arguments and "--production" not in runtime_arguments
    app_arguments = [arg for arg in runtime_arguments if arg not in (STARTUP_SPLASH_OPTION, "--dev", "--production")]
    if "--smoke-test" in runtime_arguments:
        from znactime.smoke import cli_main

        return cli_main(app_arguments)

    _set_windows_app_user_model_id()
    app = QApplication([sys.argv[0], *app_arguments])
    app.setOrganizationName(ORGANIZATION_NAME)
    app.setApplicationName(APP_NAME)
    if not _macos_bundle_supplies_icon():
        app.setWindowIcon(QIcon(str(APP_ICON_PATH)))
    target = database_path() if database is None else database
    runtime_settings = application_settings() if settings is None else settings
    splash = None
    try:
        with application_lock(target):
            if STARTUP_SPLASH_OPTION in runtime_arguments:
                from znactime.ui.quick.startup_splash import StartupSplash

                splash = StartupSplash(APP_ICON_PATH, runtime_settings)
                splash.show()
                app.processEvents()
            legacy_day_hours, _show_expected_end = load_work_schedule_settings(
                runtime_settings
            )
            repository = open_or_initialize_repository(
                default_workday_minutes=round(legacy_day_hours * 60),
                target=target,
            )
            if repository is None:
                return 0
            window = None
            reopen_server = None
            try:
                window = TimeTrackerApp(repository=repository, settings=runtime_settings, quit_on_close=quit_on_close)
                if splash is not None:
                    splash.wait_for_frame(window.window)
                window.show()
                if sys.platform == "win32":
                    from znactime.ui.quick.windows_reopen import listen_for_reopen

                    reopen_server = listen_for_reopen(target, window.tray.open_main_window)
                return app.exec()
            finally:
                if reopen_server is not None:
                    reopen_server.close()
                if window is not None:
                    window.shutdown()
                repository.close()
    except ApplicationAlreadyRunning:
        if sys.platform == "win32":
            from znactime.ui.quick.windows_reopen import request_reopen

            if request_reopen(target):
                return 0
        _show_already_running_dialog()
        return 0
    finally:
        if splash is not None:
            splash.finish_startup()


if __name__ == "__main__":
    sys.exit(main())
