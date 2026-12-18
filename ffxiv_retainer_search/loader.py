"""CSV loading and column normalization for FFXIV retainer/saddlebag exports."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

ITEM_COLUMNS = ("item_name", "item name", "item", "name")
QTY_COLUMNS = ("quantity", "qty", "count", "amount", "stack")
RETAINER_COLUMNS = ("retainer", "location", "source", "container", "owner")
SLOT_COLUMNS = ("slot", "tab", "bag", "page")
HQ_COLUMNS = ("hq", "high_quality", "high quality")


@dataclass(frozen=True)
class InventoryEntry:
    """A single item stack from an exported retainer or saddlebag CSV."""

    item_name: str
    quantity: int
    retainer: str
    slot: str
    hq: bool
    source_file: str


def _find_column(headers: Iterable[str], candidates: tuple[str, ...]) -> str | None:
    lowered = {h.strip().lower(): h for h in headers if h is not None}
    for candidate in candidates:
        if candidate in lowered:
            return lowered[candidate]
    return None


def _parse_bool(value: str | None) -> bool:
    if not value:
        return False
    return value.strip().lower() in {"1", "true", "yes", "y", "hq"}


def _parse_int(value: str | None) -> int:
    if not value or not value.strip():
        return 1
    cleaned = value.strip().replace(",", "")
    return int(cleaned)


def load_csv_file(path: Path) -> list[InventoryEntry]:
    """Load a single CSV file into InventoryEntry records."""
    entries: list[InventoryEntry] = []
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            return entries

        item_col = _find_column(reader.fieldnames, ITEM_COLUMNS)
        if item_col is None:
            raise ValueError(
                f"Could not find an item name column in {path}. "
                f"Expected one of: {', '.join(ITEM_COLUMNS)}"
            )

        qty_col = _find_column(reader.fieldnames, QTY_COLUMNS)
        retainer_col = _find_column(reader.fieldnames, RETAINER_COLUMNS)
        slot_col = _find_column(reader.fieldnames, SLOT_COLUMNS)
        hq_col = _find_column(reader.fieldnames, HQ_COLUMNS)

        for row in reader:
            raw_name = (row.get(item_col) or "").strip()
            if not raw_name:
                continue
            qty = _parse_int(row.get(qty_col)) if qty_col else 1
            retainer = (row.get(retainer_col) or "").strip() if retainer_col else ""
            if not retainer:
                retainer = path.stem
            slot = (row.get(slot_col) or "").strip() if slot_col else ""
            hq = _parse_bool(row.get(hq_col)) if hq_col else False
            entries.append(
                InventoryEntry(
                    item_name=raw_name,
                    quantity=qty,
                    retainer=retainer,
                    slot=slot,
                    hq=hq,
                    source_file=path.name,
                )
            )
    return entries


def load_inventories(paths: Iterable[Path]) -> list[InventoryEntry]:
    """Load InventoryEntry records from one or more CSV files or directories."""
    csv_files: list[Path] = []
    for path in paths:
        if path.is_dir():
            csv_files.extend(sorted(path.glob("*.csv")))
        elif path.is_file():
            csv_files.append(path)
        else:
            raise FileNotFoundError(f"Path not found: {path}")

    entries: list[InventoryEntry] = []
    for csv_file in csv_files:
        entries.extend(load_csv_file(csv_file))
    return entries
