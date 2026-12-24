"""Packaged entry point for the CareDesk local web application."""

from __future__ import annotations

import os
import shutil
import sys
import threading
import time
import webbrowser
from pathlib import Path


def _prepare_runtime_data() -> None:
    """Keep mutable SQLite data beside the executable, not in a temp bundle."""
    if not getattr(sys, "frozen", False):
        return

    executable_dir = Path(sys.executable).resolve().parent
    data_dir = executable_dir / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    database = data_dir / "db.sqlite3"

    if not database.exists():
        bundled_database = Path(getattr(sys, "_MEIPASS", executable_dir)) / "data" / "db.sqlite3"
        if bundled_database.exists():
            shutil.copy2(bundled_database, database)

    os.environ.setdefault("HELPDESK_DATA_DIR", str(data_dir))


def _open_browser() -> None:
    time.sleep(1.5)
    webbrowser.open("http://127.0.0.1:8000/")


def main() -> None:
    _prepare_runtime_data()
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

    import django
    from django.core.management import call_command, execute_from_command_line

    django.setup()
    call_command("migrate", interactive=False, verbosity=0)
    threading.Thread(target=_open_browser, daemon=True).start()
    execute_from_command_line(
        ["caredesk", "runserver", "127.0.0.1:8000", "--noreload"]
    )


if __name__ == "__main__":
    main()
