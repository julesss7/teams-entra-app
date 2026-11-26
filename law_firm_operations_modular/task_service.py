from __future__ import annotations
from pathlib import Path
import pandas as pd

APP_DIR = Path(__file__).resolve().parent
DATA_DIR = APP_DIR / "data"
TASKS_FILE = DATA_DIR / "tasks.csv"
DATA_DIR.mkdir(exist_ok=True)

TASK_COLUMNS = ["Client Name", "Matter", "Status", "Action", "Deadline", "Urgency", "Completed"]
URGENCY_ORDER = {"High": 0, "Medium": 1, "Low": 2}


def load_tasks() -> pd.DataFrame:
    if not TASKS_FILE.exists():
        return pd.DataFrame(columns=TASK_COLUMNS)
    df = pd.read_csv(TASKS_FILE, dtype=str).fillna("")
    for column in TASK_COLUMNS:
        if column not in df.columns:
            df[column] = ""
    df["Completed"] = df["Completed"].astype(str).str.lower().isin(["true", "1", "yes"])
    return df[TASK_COLUMNS]


def save_tasks(df: pd.DataFrame) -> None:
    clean = df.copy()
    clean["Completed"] = clean["Completed"].astype(bool)
    clean.to_csv(TASKS_FILE, index=False)


def sort_tasks(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df
    result = df.copy()
    result["_urgency_rank"] = result["Urgency"].map(URGENCY_ORDER).fillna(99)
    result["_deadline_sort"] = pd.to_datetime(result["Deadline"], errors="coerce")
    result = result.sort_values(
        ["Completed", "_urgency_rank", "_deadline_sort", "Client Name"],
        ascending=[True, True, True, True],
        na_position="last",
    )
    return result.drop(columns=["_urgency_rank", "_deadline_sort"])


def teams_table(df: pd.DataFrame) -> str:
    active = df.loc[~df["Completed"]].copy() if not df.empty else df
    if active.empty:
        return "No active priorities."
    display = active[["Client Name", "Matter", "Status", "Action", "Deadline", "Urgency"]].fillna("")
    headers = list(display.columns)
    rows = ["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]
    for _, row in display.iterrows():
        rows.append("| " + " | ".join(str(row[h]).replace("|", "/").replace("\n", " ") for h in headers) + " |")
    return "\n".join(rows)
