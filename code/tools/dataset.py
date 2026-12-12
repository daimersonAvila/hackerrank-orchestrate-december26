"""Read-only access to the supplied dataset (dataset/ next to code/, or DATASET_DIR)."""
from __future__ import annotations

import os
import sqlite3
from pathlib import Path

CODE_DIR = Path(__file__).resolve().parents[1]


def dataset_dir() -> Path:
    raw = os.environ.get("DATASET_DIR")
    return Path(raw).expanduser().resolve() if raw else CODE_DIR.parent / "dataset"


def connect(db_name: str) -> sqlite3.Connection:
    """Open dataset/<db_name>.sqlite read-only with dict-like rows."""
    path = dataset_dir() / f"{db_name}.sqlite"
    if not path.exists():
        raise FileNotFoundError(f"Dataset file not found: {path} (set DATASET_DIR)")
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def media_paths(media_path: str | None) -> list[Path]:
    """ads.media_path may hold several files separated by newlines (carousels)."""
    return [dataset_dir() / p.strip() for p in (media_path or "").splitlines() if p.strip()]
