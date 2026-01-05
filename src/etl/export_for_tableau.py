from __future__ import annotations
from pathlib import Path
import duckdb

def export_table(con: duckdb.DuckDBPyConnection, table: str, out_csv: Path) -> None:
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    con.execute(f"COPY {table} TO ? (HEADER, DELIMITER ',');", [str(out_csv)])

def export_all(con: duckdb.DuckDBPyConnection, export_dir: Path) -> None:
    export_table(con, "mart_executive_daily", export_dir / "tableau_executive_daily.csv")
    export_table(con, "mart_tariff_exposure_daily", export_dir / "tableau_tariff_exposure_daily.csv")
    export_table(con, "mart_supplier_risk_monthly", export_dir / "tableau_supplier_risk_monthly.csv")
    export_table(con, "mart_compliance_weekly", export_dir / "tableau_compliance_weekly.csv")
    export_table(con, "mart_line_sample", export_dir / "tableau_line_sample.csv")
