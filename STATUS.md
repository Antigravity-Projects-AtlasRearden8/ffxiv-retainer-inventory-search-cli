# Status

## What Was Built
- `ffxiv_retainer_search/loader.py`: Offline CSV loader that normalizes common FFXIV retainer/saddlebag export column names (`Item Name`/`Item`/`Name`, `Quantity`/`Qty`/`Count`, `Retainer`/`Location`, `Slot`/`Tab`/`Bag`, `HQ`) and supports single files or directories.
- `ffxiv_retainer_search/search.py`: Case-insensitive substring search by item name, minimum stack quantity (`--min-qty`), retainer/location (`--retainer`), slot/tab (`--slot`), HQ filter (`--hq`), and per-item total aggregation.
- `ffxiv_retainer_search/cli.py`: `argparse` CLI with aligned table output and `--json` output.
- `examples/retainers.csv`: Sample retainer and Chocobo Saddlebag CSV for quick testing.
- `tests/test_search.py`: Automated `pytest` suite covering CSV normalization, error handling, search filters, totals, and CLI JSON output.
- `LICENSE` (MIT, `Copyright (c) 2026 Asdale Dynamics, LLC`) and `README.md` with copy-paste usage commands.

## How to Run It
```bash
python3 -m ffxiv_retainer_search.cli "walnut" --csv examples/retainers.csv
```

Run tests:
```bash
pytest -v
```

## Verification Results
- `pytest -v`: 4 passed in 0.03s.
- `python3 -m ffxiv_retainer_search.cli "walnut" --csv examples/retainers.csv`: Returned 2 matching stacks across `Retainer-Alpha` and `Retainer-Beta` with `Totals: Claro Walnut Log: 144`.

## Known Gaps
- Expects CSV exports with a recognizable item name column; non-CSV formats (e.g., raw JSON exports) are not currently supported.
