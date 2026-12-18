"""Search and aggregation helpers for FFXIV retainer inventories."""

from __future__ import annotations

from collections import defaultdict
from typing import Iterable

from .loader import InventoryEntry


def search_entries(
    entries: Iterable[InventoryEntry],
    *,
    query: str | None = None,
    min_qty: int | None = None,
    retainer: str | None = None,
    slot: str | None = None,
    hq_only: bool = False,
) -> list[InventoryEntry]:
    """Filter inventory entries by item name, quantity, retainer, slot, and HQ."""
    q_lower = query.strip().lower() if query else None
    r_lower = retainer.strip().lower() if retainer else None
    s_lower = slot.strip().lower() if slot else None

    results: list[InventoryEntry] = []
    for entry in entries:
        if q_lower and q_lower not in entry.item_name.lower():
            continue
        if min_qty is not None and entry.quantity < min_qty:
            continue
        if r_lower and r_lower not in entry.retainer.lower():
            continue
        if s_lower and s_lower not in entry.slot.lower():
            continue
        if hq_only and not entry.hq:
            continue
        results.append(entry)

    return sorted(results, key=lambda e: (e.item_name.lower(), e.retainer.lower(), e.slot.lower()))


def summarize_totals(entries: Iterable[InventoryEntry]) -> dict[str, int]:
    """Return total quantity per item name across all matching entries."""
    totals: dict[str, int] = defaultdict(int)
    for entry in entries:
        totals[entry.item_name] += entry.quantity
    return dict(sorted(totals.items(), key=lambda kv: kv[0].lower()))
