"""Command-line interface for FFXIV retainer inventory search."""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path
from typing import Sequence

from .loader import load_inventories
from .search import search_entries, summarize_totals


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ffxiv-retainer-search",
        description="Search exported FFXIV retainer and Chocobo Saddlebag CSVs offline.",
    )
    parser.add_argument(
        "query",
        nargs="?",
        default=None,
        help="Case-insensitive substring to match against item names.",
    )
    parser.add_argument(
        "--csv",
        nargs="+",
        required=True,
        type=Path,
        help="One or more CSV files or directories containing CSV files.",
    )
    parser.add_argument(
        "--min-qty",
        type=int,
        default=None,
        help="Only show stacks with quantity >= this number.",
    )
    parser.add_argument(
        "--retainer",
        default=None,
        help="Filter by retainer/location name (case-insensitive substring).",
    )
    parser.add_argument(
        "--slot",
        default=None,
        help="Filter by slot/tab name (case-insensitive substring).",
    )
    parser.add_argument(
        "--hq",
        action="store_true",
        help="Only show High Quality (HQ) items.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Output matching entries and totals as JSON.",
    )
    return parser


def format_table(entries: list, totals: dict[str, int]) -> str:
    if not entries:
        return "No matching items found."

    headers = ("Item", "Qty", "HQ", "Retainer", "Slot")
    rows = [
        (
            e.item_name,
            str(e.quantity),
            "HQ" if e.hq else "",
            e.retainer,
            e.slot or "-",
        )
        for e in entries
    ]

    widths = [
        max(len(headers[i]), *(len(r[i]) for r in rows))
        for i in range(len(headers))
    ]
    fmt = "  ".join(f"{{:<{w}}}" for w in widths)
    lines = [
        fmt.format(*headers),
        "  ".join("-" * w for w in widths),
    ]
    for row in rows:
        lines.append(fmt.format(*row))

    lines.append("")
    lines.append("Totals:")
    for item_name, total in totals.items():
        lines.append(f"  {item_name}: {total}")

    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    entries = load_inventories(args.csv)
    matches = search_entries(
        entries,
        query=args.query,
        min_qty=args.min_qty,
        retainer=args.retainer,
        slot=args.slot,
        hq_only=args.hq,
    )
    totals = summarize_totals(matches)

    if args.as_json:
        payload = {
            "matches": [asdict(m) for m in matches],
            "totals": totals,
        }
        print(json.dumps(payload, indent=2))
    else:
        print(format_table(matches, totals))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
