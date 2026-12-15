"""Query the local MotherDuck mirror (read-only, milliseconds).

Usage: uv run tools/q.py "SELECT ... FROM main.sales ..."   [--rows 20]
Prints at most --rows rows as a compact table plus row count and data age.
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
MIRROR = ROOT / "data" / "mirror.duckdb"
STATE = ROOT / "state" / "SYNC.json"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("sql")
    ap.add_argument("--rows", type=int, default=20)
    args = ap.parse_args()
    con = duckdb.connect(str(MIRROR), read_only=True, config={"enable_external_access": False})
    rel = con.sql(args.sql)
    cols = rel.columns
    rows = rel.fetchall()
    con.close()
    print(" | ".join(cols))
    for r in rows[: args.rows]:
        print(" | ".join("" if v is None else (f"{v:.4g}" if isinstance(v, float) else str(v))
                         for v in r))
    age = ""
    if STATE.exists():
        age = f", data age {time.time() - json.loads(STATE.read_text())['synced_at']:.0f}s"
    print(f"({len(rows)} rows{', truncated' if len(rows) > args.rows else ''}{age})")


if __name__ == "__main__":
    main()
