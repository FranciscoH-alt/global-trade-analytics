from __future__ import annotations
import duckdb
from src.core.risk import compute_supplier_risk

def build_supplier_risk_monthly(con: duckdb.DuckDBPyConnection) -> None:
    df = con.execute(
        """
        SELECT
          date_trunc('month', import_date) AS month,
          supplier_name,
          supplier_country,
          SUM(customs_value_usd) AS total_customs_value_usd,
          SUM(duty_estimated_usd) AS total_duty_estimated_usd,
          AVG(COALESCE(effective_tariff_rate, 0)) AS avg_effective_tariff_rate,
          AVG(
            CASE WHEN (flag_missing_hs6 + flag_quantity_issue + flag_risky_country + flag_high_value) > 0 THEN 1 ELSE 0 END
          ) AS flag_rate
        FROM clean_import_lines
        GROUP BY 1,2,3
        ORDER BY 1,2,3;
        """
    ).df()

    df2 = compute_supplier_risk(df)

    con.execute("DROP TABLE IF EXISTS mart_supplier_risk_monthly;")
    con.register("tmp_supplier_risk", df2)
    con.execute("CREATE TABLE mart_supplier_risk_monthly AS SELECT * FROM tmp_supplier_risk;")
    con.unregister("tmp_supplier_risk")
