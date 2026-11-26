from __future__ import annotations
import csv
import re
from datetime import date, datetime
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
LOG_DIR = APP_DIR / "logs"
RENAMING_LOG = LOG_DIR / "renaming_log.csv"
LOG_DIR.mkdir(exist_ok=True)


def safe_component(value: str, fallback: str = "Unknown") -> str:
    value = value.strip() or fallback
    value = re.sub(r'[<>:"/\\|?*]+', "-", value)
    value = re.sub(r"\s+", "-", value)
    value = re.sub(r"-+", "-", value)
    return value.strip("-._") or fallback


def build_new_filename(original_name: str, client: str, matter: str, document_type: str, document_date: date) -> str:
    suffix = Path(original_name).suffix.lower()
    parts = [document_date.isoformat(), safe_component(client, "Client"), safe_component(matter, "Matter"), safe_component(document_type, "Document")]
    return "_".join(parts) + suffix


def unique_destination(folder: Path, filename: str) -> Path:
    candidate = folder / filename
    counter = 2
    while candidate.exists():
        candidate = folder / f"{Path(filename).stem}_{counter}{Path(filename).suffix}"
        counter += 1
    return candidate


def append_renaming_log(rows: list[dict[str, str]]) -> None:
    exists = RENAMING_LOG.exists()
    with RENAMING_LOG.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["timestamp", "original_name", "new_name", "destination", "status"])
        if not exists:
            writer.writeheader()
        writer.writerows(rows)
