"""Tests for ffxiv_retainer_search."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from ffxiv_retainer_search.cli import main
from ffxiv_retainer_search.loader import load_csv_file, load_inventories
from ffxiv_retainer_search.search import search_entries, summarize_totals


def test_load_csv_normalizes_columns(tmp_path: Path) -> None:
    csv_file = tmp_path / "RetainerOne.csv"
    csv_file.write_text(
        "Item,Qty,Location,Bag,HQ\n"
        "Claro Walnut Log,99,Retainer-Alpha,Tab 1,no\n"
        "Turali Pineapple,12,,Page 2,yes\n",
        encoding="utf-8",
    )
    entries = load_csv_file(csv_file)
    assert len(entries) == 2
    assert entries[0].item_name == "Claro Walnut Log"
    assert entries[0].quantity == 99
    assert entries[0].retainer == "Retainer-Alpha"
    assert entries[0].slot == "Tab 1"
    assert entries[0].hq is False

    # Missing retainer falls back to filename stem
    assert entries[1].retainer == "RetainerOne"
    assert entries[1].hq is True


def test_load_csv_missing_item_column_raises(tmp_path: Path) -> None:
    bad_csv = tmp_path / "bad.csv"
    bad_csv.write_text("Foo,Bar\n1,2\n", encoding="utf-8")
    with pytest.raises(ValueError, match="item name column"):
        load_csv_file(bad_csv)


def test_search_filters_and_totals(tmp_path: Path) -> None:
    csv_file = tmp_path / "inv.csv"
    csv_file.write_text(
        "Item Name,Quantity,Retainer,Slot,HQ\n"
        "Claro Walnut Log,99,Retainer-Alpha,Tab 1,false\n"
        "Claro Walnut Log,45,Retainer-Beta,Tab 2,false\n"
        "Grade 8 Dark Matter,48,Chocobo Saddlebag,Page 1,false\n"
        "Turali Pineapple,12,Retainer-Alpha,Tab 3,true\n",
        encoding="utf-8",
    )
    entries = load_inventories([csv_file])

    walnut = search_entries(entries, query="walnut")
    assert len(walnut) == 2
    assert summarize_totals(walnut) == {"Claro Walnut Log": 144}

    min_50 = search_entries(entries, query="walnut", min_qty=50)
    assert len(min_50) == 1
    assert min_50[0].retainer == "Retainer-Alpha"

    hq_only = search_entries(entries, hq_only=True)
    assert len(hq_only) == 1
    assert hq_only[0].item_name == "Turali Pineapple"

    saddlebag = search_entries(entries, retainer="saddlebag", slot="page 1")
    assert len(saddlebag) == 1
    assert saddlebag[0].item_name == "Grade 8 Dark Matter"


def test_cli_json_output(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    csv_file = tmp_path / "inv.csv"
    csv_file.write_text(
        "Item Name,Quantity,Retainer,Slot,HQ\n"
        "Claro Walnut Log,99,Retainer-Alpha,Tab 1,false\n"
        "Claro Walnut Log,45,Retainer-Beta,Tab 2,false\n",
        encoding="utf-8",
    )
    rc = main(["walnut", "--csv", str(csv_file), "--json"])
    assert rc == 0
    captured = capsys.readouterr()
    data = json.loads(captured.out)
    assert len(data["matches"]) == 2
    assert data["totals"] == {"Claro Walnut Log": 144}
