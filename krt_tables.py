"""Vorgerechnetes Leduc-Gleichgewicht (data/tables.json): Erzeuger-Hash, Laden und Schreiben. Die Datei entsteht mit tools/make_grid.py."""

import hashlib
import json
from pathlib import Path

import krt_constants as C

ROOT = Path(__file__).resolve().parent
TABLES_FILE = ROOT / "data" / "tables.json"


def source_hash() -> str:
    """Hash der Quelldateien, aus denen die Datei gerechnet ist (Zeilenenden normalisiert, damit Windows und Linux dasselbe sagen)."""
    h = hashlib.sha256()
    for name in C.TABLE_SOURCES:
        h.update((ROOT / name).read_bytes().replace(b"\r\n", b"\n"))
    return h.hexdigest()


def load_tables(path: Path = TABLES_FILE):
    """Der Inhalt der Datei oder None, wenn sie fehlt, zu einem anderen Rechencode oder zu einer anderen Schrittzahl gehört."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if data.get("erzeuger") != source_hash() or data.get("schritte") != C.LEDUC_STEPS:
        return None
    return data


def write_tables(data: dict, path: Path = TABLES_FILE) -> None:
    path.parent.mkdir(exist_ok=True)
    path.write_bytes((json.dumps(data, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
