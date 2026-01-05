from __future__ import annotations
import duckdb

def build_marts(con: duckdb.DuckDBPyConnection) -> None:
    con.execute("DROP TABLE IF EXISTS mart_executive_daily;")
    con.execute(
        """
        CREATE TABLE mart_executive_daily AS
        SELECT
          import_date,
          COUNT(*) AS total_lines,
          SUM(customs_value_usd) AS total_customs_value_usd,
          SUM(duty_estimated_usd) AS total_duty_estimated_usd,
          AVG(COALESCE(effective_tariff_rate, 0)) AS avg_effective_tariff_rate,
          AVG(
            CASE WHEN (flag_missing_hs6 + flag_quantity_issue + flag_risky_country + flag_high_value) > 0 THEN 1 ELSE 0 END
          ) AS pct_flagged_lines
        FROM clean_import_lines
        GROUP BY 1
        ORDER BY 1;
        """
    )

    con.execute("DROP TABLE IF EXISTS mart_tariff_exposure_daily;")
    con.execute(
        """
        CREATE TABLE mart_tariff_exposure_daily AS
        SELECT
          import_date,
          supplier_country,
          hs6,
          SUM(customs_value_usd) AS customs_value_usd,
          SUM(duty_estimated_usd) AS duty_estimated_usd,
          AVG(COALESCE(effective_tariff_rate, 0)) AS effective_tariff_rate,
          MAX(population) AS population
        FROM clean_import_lines
        GROUP BY 1,2,3
        ORDER BY 1,2,3;
        """
    )

    con.execute("DROP TABLE IF EXISTS mart_compliance_weekly;")
    con.execute(
        """
        CREATE TABLE mart_compliance_weekly AS
        SELECT
          date_trunc('week', import_date) AS week,
          COUNT(*) AS total_lines,
          SUM(flag_missing_hs6) AS flag_missing_hs6_count,
          SUM(flag_high_value) AS flag_high_value_count,
          SUM(flag_risky_country) AS flag_risky_country_count,
          SUM(flag_quantity_issue) AS flag_quantity_issue_count,
          AVG(
            CASE WHEN (flag_missing_hs6 + flag_quantity_issue + flag_risky_country + flag_high_value) > 0 THEN 1 ELSE 0 END
          ) AS pct_flagged_lines
        FROM clean_import_lines
        GROUP BY 1
        ORDER BY 1;
        """
    )

    con.execute("DROP TABLE IF EXISTS mart_line_sample;")
    con.execute(
        """
        CREATE TABLE mart_line_sample AS
        SELECT *
        FROM clean_import_lines
        USING SAMPLE 1500 ROWS;
        """
    )
