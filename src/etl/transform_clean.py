from __future__ import annotations
import duckdb

def transform_clean(con: duckdb.DuckDBPyConnection) -> None:
    con.execute("DROP TABLE IF EXISTS clean_import_lines;")
    con.execute(
        """
        CREATE TABLE clean_import_lines AS
        WITH base AS (
          SELECT
            entry_id,
            CAST(import_date AS DATE) AS import_date,
            supplier_name,
            supplier_country,
            CAST(hs6 AS VARCHAR) AS hs6,
            incoterm,
            mode,
            CAST(quantity AS BIGINT) AS quantity,
            CAST(unit_price AS DOUBLE) AS unit_price,
            CAST(customs_value_usd AS DOUBLE) AS customs_value_usd,
            currency
          FROM raw_import_lines
        ),
        enriched AS (
          SELECT
            b.*,
            r.tariff_response_rate AS effective_tariff_rate,
            r.tariff_alleged_rate AS alleged_tariff_rate,
            r.population,
            r.us_2024_exports,
            r.us_2024_imports,
            r.us_2024_deficit,
            (b.customs_value_usd * COALESCE(r.tariff_response_rate, 0)) AS duty_estimated_usd
          FROM base b
          LEFT JOIN ref_country_tariffs r
            ON b.supplier_country = r.country
        )
        SELECT
          *,
          CASE
            WHEN hs6 IS NULL THEN 1
            WHEN length(CAST(hs6 AS VARCHAR)) <> 6 THEN 1
            ELSE 0
          END AS flag_missing_hs6,
          CASE WHEN quantity IS NULL OR quantity <= 0 THEN 1 ELSE 0 END AS flag_quantity_issue,
          CASE WHEN supplier_country IN ('China','Russia','Iran') THEN 1 ELSE 0 END AS flag_risky_country,
          CASE WHEN customs_value_usd IS NOT NULL AND customs_value_usd > 500000 THEN 1 ELSE 0 END AS flag_high_value
        FROM enriched;
        """
    )
