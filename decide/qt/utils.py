import logging
import os
import subprocess
import sys
import traceback
from pathlib import Path

from PyQt6.QtWidgets import QMessageBox

from decide.qt import app

logger = logging.getLogger(__name__)


def open_file_natively(path) -> None:
    if sys.platform.startswith("darwin"):
        subprocess.call(("open", path))  # noqa: S603
    elif os.name == "nt":
        os.startfile(path)  # noqa: S606
    elif os.name == "posix":
        subprocess.call(("xdg-open", path))  # noqa: S603


def cli_command() -> tuple[str, list[str]]:
    """The program, and its leading arguments, that starts the command line interface.

    An installed (frozen) build has no Python interpreter to call, it ships a `decide-cli`
    executable next to the GUI executable instead.
    """
    if getattr(sys, "frozen", False):
        suffix = ".exe" if os.name == "nt" else ""
        return str(Path(sys.executable).with_name(f"decide-cli{suffix}")), []

    return sys.executable, ["-m", "decide.cli"]


def exception_hook(_exctype, ex, _traceback) -> None:
    """Setting the system exception hook so the exception will be logged and the log file
    displayed.
    """
    tb_text = exception_to_string(ex)
    logger.exception(tb_text)

    from decide.qt.mainwindow.errordialog import ErrorDialog  # noqa: PLC0415

    error_dialog = ErrorDialog(tb_text, parent=app)
    sys.exit(error_dialog.exec())


def exception_to_string(ex) -> str:
    tb_lines = traceback.format_exception(ex.__class__, ex, ex.__traceback__)
    return "".join(tb_lines)


def show_user_error(self, message: str) -> None:
    QMessageBox.about(self, "Input data invalid", str(message))
