import os
import sqlite3

from pathlib import Path


def get_database_path() -> Path:
    data_dir = os.getenv("AETHER_DATA_DIR", "./data")
    directory = Path(data_dir).expanduser().resolve()
    return directory / "aether.db"


def connect_database(path: Path | None = None) -> sqlite3.Connection:
    database_path = path or get_database_path()
    database_path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(database_path, timeout=10)
    connection.row_factory = sqlite3.Row

    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA busy_timeout = 10000")

    return connection