# FFXIV Retainer Inventory Search CLI

A zero-dependency, offline Python CLI for Final Fantasy XIV players to search exported retainer and Chocobo Saddlebag CSVs by item name, quantity, retainer, slot, and HQ status—so you stop re-buying materials you already hoarded.

Created by **Asdale Dynamics, LLC**.

## Features

- **100% offline & local-first**: No game client, Dalamud plugin, account login, or internet connection required.
- **Flexible CSV support**: Automatically recognizes common column names (`Item Name`/`Item`/`Name`, `Quantity`/`Qty`/`Count`, `Retainer`/`Location`, `Slot`/`Tab`/`Bag`, `HQ`).
- **Multi-file & directory loading**: Pass one or more CSV files or an entire folder of exported retainer CSVs.
- **Totals across retainers**: Displays both individual stack locations and total owned quantity per item.
- **JSON output**: Use `--json` for scripting or piping into other tools.

## Usage

Run directly with Python (no external dependencies required):

```bash
# Search for "walnut" in the included example CSV
python3 -m ffxiv_retainer_search.cli "walnut" --csv examples/retainers.csv

# Filter by minimum stack size
python3 -m ffxiv_retainer_search.cli "walnut" --csv examples/retainers.csv --min-qty 50

# Search only your Chocobo Saddlebag
python3 -m ffxiv_retainer_search.cli --csv examples/retainers.csv --retainer "saddlebag"

# Show only High Quality (HQ) items
python3 -m ffxiv_retainer_search.cli --csv examples/retainers.csv --hq

# Output as JSON
python3 -m ffxiv_retainer_search.cli "walnut" --csv examples/retainers.csv --json
```

Optional editable install (creates the `ffxiv-retainer-search` command):

```bash
pip install -e .
ffxiv-retainer-search "walnut" --csv examples/retainers.csv
```

## Running Tests

```bash
pytest
```

## License

MIT License — Copyright (c) 2026 Asdale Dynamics, LLC. See [LICENSE](LICENSE).
