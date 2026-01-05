from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import duckdb

@dataclass(frozen=True)
class Paths:
    root: Path
    data: Path
    exports: Path
    db_file: Path
    raw_csv: Path
    tariff_csv: Path

def get_paths() -> Paths:
    root = Path(__file__).resolve().parents[2]
    data = root / "data"
    exports = data / "tableau_export"
    db_file = root / "trade.duckdb"
    raw_csv = data / "raw_import_lines.csv"
    tariff_csv = data / "tariff_population.csv"
    return Paths(root, data, exports, db_file, raw_csv, tariff_csv)

def connect() -> duckdb.DuckDBPyConnection:
    p = get_paths()
    p.data.mkdir(parents=True, exist_ok=True)
    p.exports.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(p.db_file))
    con.execute("PRAGMA threads=4;")
    return con
