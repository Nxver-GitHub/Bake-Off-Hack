"""Data-quality checks on the local MotherDuck mirror. Zero LLM tokens.

The organizers plant false/garbage data. This flags it so agents don't trust it:
  - decoy tables (backup/old/test/tmp/copy/v2/legacy/draft/sample/fake/deprecated)
  - columns with heavy NULLs, negative money/quantity values, extreme outliers (IQR)
  - impossible dates (before 1990 / after 2100) and dates far outside the bulk
  - exact duplicate rows
  - price * qty != revenue mismatches (when such columns exist)
  - duplicate keys in *_id columns that look like primary keys
Writes state/DQ.md (full list) and prints <= 20 lines. md_sync.py calls run() after
each refresh; run by hand: uv run tools/dq.py [table ...]
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
MIRROR = ROOT / "data" / "mirror.duckdb"
OUT = ROOT / "state" / "DQ.md"
DECOY = re.compile(r"(backup|_old$|^old_|_bak$|_tmp$|^tmp_|_copy$|_v\d+$|legacy|deprecated|_archive$|staging|_fake$)", re.I)
MONEY_QTY = re.compile(r"(price|cost|qty|quantity|units|revenue|sales|amount|wage|hours|total|sold|baked|stock)", re.I)
PRICE = re.compile(r"^(unit_)?price$", re.I)
QTY = re.compile(r"^(qty|quantity|units|units_sold|sold)$", re.I)
REV = re.compile(r"^(revenue|total|amount|sales|line_total|net_sales)$", re.I)


def _q(name: str) -> str:
    return '"' + name.replace('"', '""') + '"'


def _tables(con: duckdb.DuckDBPyConnection) -> list[str]:
    rows = con.execute("SELECT schema_name, table_name FROM duckdb_tables()").fetchall()
    return [f"{s}.{t}" for s, t in rows]


def _check_table(con: duckdb.DuckDBPyConnection, t: str) -> list[str]:
    s, name = t.split(".", 1)
    ref = f"{_q(s)}.{_q(name)}"
    flags: list[str] = []
    if DECOY.search(name):
        flags.append(f"DECOY? {t}: table name suggests backup/test/old copy; prefer the canonical table")
    n = con.execute(f"SELECT count(*) FROM {ref}").fetchall()[0][0]
    if n == 0:
        return flags  # empty question/answer tables are normal before an order is released
    dup = n - con.execute(f"SELECT count(*) FROM (SELECT DISTINCT * FROM {ref})").fetchall()[0][0]
    if dup:
        flags.append(f"DUP-ROWS {t}: {dup} exact duplicate rows of {n} (dedupe before summing)")
    summ = con.execute(f"SUMMARIZE {ref}").fetchall()
    cols = [d[0] for d in con.execute(f"SUMMARIZE {ref}").description]
    idx = {c: i for i, c in enumerate(cols)}
    names = []
    for r in summ:
        col, typ = r[idx["column_name"]], str(r[idx["column_type"]]).upper()
        names.append(col)
        nullp = float(r[idx["null_percentage"]] or 0)
        if nullp > 20:
            flags.append(f"NULLS {t}.{col}: {nullp:.0f}% null")
        numeric = any(k in typ for k in ("INT", "DOUBLE", "DECIMAL", "FLOAT", "REAL", "NUMERIC"))
        if numeric:
            mn, q25, q75, mx = (r[idx[k]] for k in ("min", "q25", "q75", "max"))
            try:
                mn, q25, q75, mx = (float(x) for x in (mn, q25, q75, mx))
            except (TypeError, ValueError):
                continue
            if MONEY_QTY.search(col) and mn < 0:
                k = con.execute(f"SELECT count(*) FROM {ref} WHERE {_q(col)} < 0").fetchall()[0][0]
                flags.append(f"NEGATIVE {t}.{col}: {k} rows < 0 (min {mn:g})")
            iqr = q75 - q25
            if iqr > 0:
                hi, lo = q75 + 20 * iqr, q25 - 20 * iqr
                k = con.execute(f"SELECT count(*) FROM {ref} WHERE {_q(col)} > {hi} OR {_q(col)} < {lo}").fetchall()[0][0]
                if k:
                    flags.append(f"OUTLIER {t}.{col}: {k} rows beyond 20xIQR (max {mx:g}, q75 {q75:g})")
        if "DATE" in typ or "TIMESTAMP" in typ:
            k = con.execute(f"SELECT count(*) FROM {ref} WHERE year({_q(col)}) < 1990 OR year({_q(col)}) > 2100").fetchall()[0][0]
            if k:
                flags.append(f"BAD-DATE {t}.{col}: {k} rows before 1990 or after 2100")
        if col.lower().endswith("_id") or col.lower() == "id":
            approx = r[idx["approx_unique"]]
            if col.lower() in ("id", f"{name.rstrip('s')}_id") and approx is not None:
                d = n - con.execute(f"SELECT count(DISTINCT {_q(col)}) FROM {ref}").fetchall()[0][0]
                if d:
                    flags.append(f"DUP-KEY {t}.{col}: {d} repeated keys")
    p = next((c for c in names if PRICE.match(c)), None)
    qn = next((c for c in names if QTY.match(c)), None)
    rv = next((c for c in names if REV.match(c)), None)
    if p and qn and rv:
        k = con.execute(
            f"SELECT count(*) FROM {ref} WHERE abs({_q(rv)} - {_q(p)}*{_q(qn)}) > 0.01*greatest(1, abs({_q(rv)}))"
        ).fetchall()[0][0]
        if k:
            flags.append(f"RECONCILE {t}: {k}/{n} rows where {rv} != {p}*{qn}")
    return flags


def run(tables: list[str] | None = None) -> list[str]:
    if not MIRROR.exists():
        return ["no mirror yet (run tools/md_sync.py --once)"]
    con = duckdb.connect(str(MIRROR), read_only=True)
    targets = [t for t in (tables or _tables(con)) if not t.endswith("__history")]  # snapshots duplicate live tables
    flags: list[str] = []
    for t in targets:
        try:
            flags += _check_table(con, t)
        except duckdb.Error as err:
            flags.append(f"ERROR {t}: {str(err)[:120]}")
    con.close()
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text("# Data-quality flags (auto, tools/dq.py)\n"
                   "Treat flagged tables/columns as suspect: filter, dedupe or cross-check before use.\n\n"
                   + ("\n".join(f"- {f}" for f in flags) if flags else "- none") + "\n")
    return flags


if __name__ == "__main__":
    found = run(sys.argv[1:] or None)
    for f in found[:20]:
        print(f)
    print(f"({len(found)} flags; full list in state/DQ.md)")
