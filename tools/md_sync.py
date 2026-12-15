"""Mirror an authorized MotherDuck share into a local DuckDB file, continuously.

Agents then query data/mirror.duckdb locally (ms, zero MCP round trips) via
`uv run tools/q.py "SQL"`. Each refresh copies only tables whose row count
changed, writes to a temp file and atomically swaps it in, so readers never
see a half-written mirror. New tables trigger a local status message.

Needs BAKERY_SHARE and motherduck_token in .env for your own authorized data.
Usage: uv run tools/md_sync.py            # loop every 60 s
       uv run tools/md_sync.py --once     # single refresh
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import time
from pathlib import Path

import duckdb
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")
SHARE = os.environ.get("BAKERY_SHARE", "").strip()
MIRROR = ROOT / "data" / "mirror.duckdb"
TMP = ROOT / "data" / "mirror.tmp.duckdb"
STATE = ROOT / "state" / "SYNC.json"
# Small tables whose rows change in place (same row count), so a count check misses them.
ALWAYS_COPY = frozenset({"products", "production_plans", "commitments", "publications",
                         "ingredient_stock", "ingredient_orders", "online_catalog", "context"})


def _token() -> str:
    """motherduck_token or MOTHERDUCK_TOKEN, from env or .env; last non-empty wins, quotes stripped."""
    for k in ("motherduck_token", "MOTHERDUCK_TOKEN"):
        if os.environ.get(k, "").strip():
            return os.environ[k].strip().strip("'\"")
    val = ""
    env_file = ROOT / ".env"
    if env_file.exists():
        for line in env_file.read_text().splitlines():
            line = line.strip().removeprefix("export ").strip()
            if line.lower().startswith("motherduck_token="):
                v = line.split("=", 1)[1].strip().strip("'\"")
                val = v or val
    return val


def _notify(msg: str) -> None:
    # Local status only: this public edition has no external notification service.
    print(msg, flush=True)


def _ident(name: str) -> str:
    return '"' + name.replace('"', '""') + '"'


def _literal(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


def _remote_counts(con: duckdb.DuckDBPyConnection) -> dict[str, int]:
    tables = con.execute(
        "SELECT schema_name, table_name FROM duckdb_tables() WHERE database_name='bakery' "
        "AND NOT contains(table_name, '__')"  # skip __history copies and empty question packs
    ).fetchall()
    # One round trip for all counts (947 tables x 2 s latency would take ~30 min otherwise).
    counts: dict[str, int] = {}
    for i in range(0, len(tables), 200):
        chunk = tables[i:i + 200]
        sql = " UNION ALL ".join(
            f"SELECT {_literal(s + '.' + t)} AS t, count(*) AS n FROM bakery.{_ident(s)}.{_ident(t)}" for s, t in chunk)
        counts.update(dict(con.execute(sql).fetchall()))
    return counts


def refresh(prev: dict[str, int]) -> dict[str, int]:
    con = duckdb.connect()  # in-memory; md: attach uses motherduck_token from env
    con.execute(f"ATTACH IF NOT EXISTS {_literal(SHARE)} AS bakery (READ_ONLY)")
    counts = _remote_counts(con)
    changed = [t for t, n in counts.items()
               if prev.get(t) != n or (n and t.split(".", 1)[1] in ALWAYS_COPY)]
    if not changed and MIRROR.exists():
        con.close()
        return counts
    if MIRROR.exists():
        shutil.copyfile(MIRROR, TMP)
    con.execute(f"ATTACH {_literal(str(TMP))} AS local")
    for t in changed:
        s, name = t.split(".", 1)
        con.execute(f'CREATE SCHEMA IF NOT EXISTS local.{_ident(s)}')
        con.execute(f'CREATE OR REPLACE TABLE local.{_ident(s)}.{_ident(name)} AS '
                    f'SELECT * FROM bakery.{_ident(s)}.{_ident(name)}')
    con.close()
    os.replace(TMP, MIRROR)  # atomic swap
    new = [t for t in counts if t not in prev]
    if prev and new:
        _notify(f"New tables in MotherDuck: {', '.join(new)[:150]}")
    stamp = time.strftime("%H:%M:%S")
    print(f"[{stamp}] synced {len(changed)}/{len(counts)} tables: "
          + ", ".join(f"{t}={counts[t]}" for t in changed)[:300])
    sys.path.insert(0, str(ROOT / "tools"))
    import dq  # noqa: E402  (local module)
    flags = dq.run()  # full re-check: flags must reflect the whole mirror
    print(f"[{stamp}] dq: {len(flags)} flags -> state/DQ.md")
    if prev and flags:
        _notify(f"Data-quality: {len(flags)} flags after sync (see state/DQ.md)")
    return counts


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--every", type=int, default=60, help="seconds between refreshes")
    ap.add_argument("--once", action="store_true")
    args = ap.parse_args()
    if not SHARE:
        sys.exit("md_sync: set BAKERY_SHARE to a read-only share you are authorized to access")
    if args.every < 1:
        sys.exit("md_sync: --every must be at least 1 second")
    token = _token()
    if not token:
        sys.exit("md_sync: set motherduck_token in .env (MotherDuck -> Settings -> Access Tokens)")
    os.environ["motherduck_token"] = token  # DuckDB's md: attach reads this
    MIRROR.parent.mkdir(parents=True, exist_ok=True)
    STATE.parent.mkdir(parents=True, exist_ok=True)
    prev: dict[str, int] = {}
    if MIRROR.exists() and STATE.exists():  # restart: resume from the last sync, don't recopy all
        try:
            prev = json.loads(STATE.read_text()).get("tables", {})
        except (ValueError, OSError) as err:
            print(f"[md_sync] could not read {STATE.name}, full resync: {err}", file=sys.stderr)
    while True:
        try:
            prev = refresh(prev)
            STATE.write_text(json.dumps({"synced_at": time.time(), "tables": prev}))
        except Exception as err:  # network blips on venue Wi-Fi: log and keep looping
            print(f"[md_sync] {type(err).__name__}: {str(err)[:200]}", file=sys.stderr)
        if args.once:
            return
        time.sleep(args.every)


if __name__ == "__main__":
    main()
