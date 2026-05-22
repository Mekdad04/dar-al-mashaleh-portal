"""CSV export utilities (offline)."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Iterable

from models.entities import Client


def export_clients_csv(clients: Iterable[Client], path: str | Path) -> Path:
    """
    Export client names + phone numbers to a UTF-8 CSV with BOM,
    so Excel opens Arabic correctly without manual encoding selection.
    """
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["#", "الاسم", "رقم الموبايل"])
        for idx, c in enumerate(clients, start=1):
            writer.writerow([idx, c.name, c.phone])
    return out
