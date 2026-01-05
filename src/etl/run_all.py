from __future__ import annotations

from src.core.db import connect, get_paths
from src.etl.generate_synthetic import generate_import_lines
from src.etl.load_raw import load_raw_csv, load_tariff_reference
from src.etl.transform_clean import transform_clean
from src.etl.build_marts import build_marts
from src.etl.build_risk_mart import build_supplier_risk_monthly
from src.etl.export_for_tableau import export_all

def main() -> None:
    p = get_paths()
    p.data.mkdir(parents=True, exist_ok=True)
    p.exports.mkdir(parents=True, exist_ok=True)

    if not p.tariff_csv.exists():
        raise FileNotFoundError(
            f"Missing tariff dataset at {p.tariff_csv}. "
            "Put your 'Tariff Calculations plus Population' file there and rename to tariff_population.csv"
        )

    # 1) Generate 50k synthetic import lines using your country list
    generate_import_lines(
        output_csv=p.raw_csv,
        tariff_csv=p.tariff_csv,
        n=50_000,
        days_back=180,
    )

    con = connect()
    try:
        # 2) Load raw + reference
        load_raw_csv(con, p.raw_csv)
        load_tariff_reference(con, p.tariff_csv)

        # 3) Clean + enrich (country-based tariffs)
        transform_clean(con)

        # 4) Marts
        build_marts(con)
        build_supplier_risk_monthly(con)

        # 5) Export Tableau CSVs
        export_all(con, p.exports)

        print("✅ Done. Tableau exports created in:", p.exports)
    finally:
        con.close()

if __name__ == "__main__":
    main()
