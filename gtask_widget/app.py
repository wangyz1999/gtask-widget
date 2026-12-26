"""Entry point: single-instance guard, tray icon, and the widget window."""

from __future__ import annotations

import argparse
import getpass
import logging
import os
import sys
import tempfile
from logging.handlers import RotatingFileHandler
from pathlib import Path

from PySide6.QtCore import QLibraryInfo, Qt, QTimer, QTranslator
from PySide6.QtGui import QGuiApplication
from PySide6.QtNetwork import QLocalServer, QLocalSocket
from PySide6.QtWidgets import QApplication, QSystemTrayIcon

from . import APP_ID, APP_NAME, __version__
from .i18n import detect_system_language, is_zh, resolve_language, set_language, tr
from .storage import Settings, data_dir


def _install_qt_translator(app: QApplication, holders: list[QTranslator], zh: bool) -> None:
    """Install or remove Qt's built-in Simplified Chinese translator (edit menus, dialogs, etc.)."""
    for t in holders:
        app.removeTranslator(t)
    holders.clear()
    if not zh:
        return
    dirs: list[Path] = []
    if hasattr(sys, "_MEIPASS"):
        dirs.append(Path(sys._MEIPASS) / "PySide6" / "translations")
    dirs.append(Path(QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)))
    for name in ("qtbase_zh_CN.qm", "qt_zh_CN.qm"):
        for d in dirs:
            p = d / name
            if p.exists():
                t = QTranslator(app)
                if t.load(str(p)):
                    app.installTranslator(t)
                    holders.append(t)
                    break


def _parse_args(argv):
    ap = argparse.ArgumentParser(prog="gtask-widget", description=tr("app.desc", app=APP_NAME))
    ap.add_argument("--demo", action="store_true", help=tr("arg.demo"))
    ap.add_argument("--version", action="version", version=f"{APP_NAME} {__version__}")
    return ap.parse_args(argv)


def _setup_logging(demo: bool) -> None:
    handlers: list[logging.Handler] = []
    if not demo:
        try:
            handlers.append(RotatingFileHandler(data_dir() / "gtask-widget.log", maxBytes=256_000,
                                                backupCount=1, encoding="utf-8"))
        except OSError:
            pass
    if sys.stderr is not None:
        handlers.append(logging.StreamHandler())
    logging.basicConfig(level=logging.INFO, handlers=handlers,
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")


def _server_name() -> str:
    try:
        user = getpass.getuser()
    except Exception:  # noqa: BLE001
        user = "user"
    return f"{APP_ID}-{user}"


def _notify_running_instance(name: str) -> bool:
    sock = QLocalSocket()
    sock.connectToServer(name)
    if sock.waitForConnected(300):
        sock.write(b"show")
        sock.flush()
        sock.waitForBytesWritten(300)
        sock.disconnectFromServer()
        return True
    return False


def main(argv: list[str] | None = None) -> int:
    set_language(detect_system_language())
    args = _parse_args(sys.argv[1:] if argv is None else argv)
    if args.demo:
        os.environ.setdefault("GTASK_WIDGET_HOME", tempfile.mkdtemp(prefix="gtask-demo-"))
    _setup_logging(args.demo)
    log = logging.getLogger("gtask_widget")

    settings = Settings() if args.demo else Settings.load()
    set_language(resolve_language(settings.language))
    if sys.platform == "win32" and is_zh():
        # GDI font engine avoids DirectWrite blur & broken DemiBold weight on NotoSansSC-VF at 125% DPI.
        os.environ.setdefault("QT_QPA_PLATFORM", "windows:fontengine=gdi")

    from .ui import winfx
    winfx.set_app_id(f"wangyz1999.{APP_ID}")
    QGuiApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    app = QApplication(sys.argv[:1])
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(__version__)
    app.setQuitOnLastWindowClosed(False)
    app.setStyle("Fusion")
    translators: list[QTranslator] = []
    _install_qt_translator(app, translators, is_zh())
    from .ui.theme import app_font
    app.setFont(app_font(zh=is_zh()))

    server = None
    if not args.demo:
        name = _server_name()
        if _notify_running_instance(name):
            log.info("Already running; asked the other instance to show itself")
            return 0
        QLocalServer.removeServer(name)
        server = QLocalServer()
        server.listen(name)

    from .backend import Backend
    from .ui import icons
    from .ui.widgets import Menu
    from .ui.window import TaskWidget

    backend = Backend(demo=args.demo)
    win = TaskWidget(backend, settings, persist=not args.demo)

    tray = QSystemTrayIcon(icons.app_icon())
    tray.setToolTip(tr("tray.tooltip", app=APP_NAME))

    def quit_app():
        win._save_geometry()
        backend.shutdown()
        tray.hide()
        app.quit()

    tray_menu = Menu()
    toggle_action = tray_menu.item(tr("tray.hide"), win.toggle_visible, "blank", win.pal)
    refresh_action = tray_menu.item(tr("tray.refresh"), backend.refresh, "refresh", win.pal)
    tray_menu.addSeparator()
    quit_action = tray_menu.item(tr("tray.quit"), quit_app, "power", win.pal)

    def update_tray_menu():
        toggle_action.setText(tr("tray.hide") if win.isVisible() else tr("tray.show"))
        refresh_action.setText(tr("tray.refresh"))
        quit_action.setText(tr("tray.quit"))
        refresh_action.setEnabled(backend.state == "ready")

    def on_language_changed(_lang: str):
        _install_qt_translator(app, translators, is_zh())
        tray.setToolTip(tr("tray.tooltip", app=APP_NAME))
        update_tray_menu()

    win.languageChanged.connect(on_language_changed)
    tray_menu.aboutToShow.connect(update_tray_menu)
    tray.setContextMenu(tray_menu)
    tray.activated.connect(lambda reason: win.toggle_visible()
                           if reason == QSystemTrayIcon.ActivationReason.Trigger else None)
    tray.show()

    def hidden_hint():
        if tray.isVisible():
            tray.showMessage(APP_NAME, tr("tray.hidden_hint"),
                             icons.app_icon(), 4000)

    win.hiddenByUser.connect(hidden_hint)
    win.quitRequested.connect(quit_app)

    if server is not None:
        def on_connection():
            conn = server.nextPendingConnection()
            if conn:
                conn.readyRead.connect(lambda: (conn.readAll(), win.show(), win.raise_(), win.activateWindow()))
        server.newConnection.connect(on_connection)

    win.show()
    QTimer.singleShot(300, backend.refresh)
    log.info("%s %s started", APP_NAME, __version__)
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
