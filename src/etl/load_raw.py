from __future__ import annotations
from pathlib import Path
import duckdb

def load_raw_csv(con: duckdb.DuckDBPyConnection, raw_csv: Path) -> None:
    con.execute("DROP TABLE IF EXISTS raw_import_lines;")
    con.execute(
        """
        CREATE TABLE raw_import_lines AS
        SELECT *
        FROM read_csv_auto(?, header=true, ignore_errors=true);
        """,
        [str(raw_csv)],
    )

def load_tariff_reference(con: duckdb.DuckDBPyConnection, tariff_csv: Path) -> None:
    """
    Your file is semicolon-separated with % values and commas in numbers.
    We normalize it into ref_country_tariffs.
    """
    con.execute("DROP TABLE IF EXISTS ref_country_tariffs;")
    con.execute(
        """
        CREATE TABLE ref_country_tariffs AS
        WITH src AS (
          SELECT *
          FROM read_csv_auto(?, header=true, delim=';', ignore_errors=true)
        ),
        cleaned AS (
          SELECT
            trim(regexp_replace(CAST(Country AS VARCHAR), '\\*', '')) AS country,

            -- numeric columns might be inferred as numeric or text, so cast to VARCHAR first
            CAST(NULLIF(regexp_replace(CAST("US 2024 Deficit" AS VARCHAR), ',', ''), '') AS DOUBLE) AS us_2024_deficit,
            CAST(NULLIF(regexp_replace(CAST("US 2024 Exports" AS VARCHAR), ',', ''), '') AS DOUBLE) AS us_2024_exports,
            CAST(NULLIF(regexp_replace(CAST("US 2024 Imports (Customs Basis)" AS VARCHAR), ',', ''), '') AS DOUBLE) AS us_2024_imports,

            -- Percent strings -> 0.xx (cast to VARCHAR first)
            CAST(NULLIF(regexp_replace(CAST("Trump Tariffs Alleged" AS VARCHAR), '%', ''), '') AS DOUBLE) / 100.0 AS tariff_alleged_rate,
            CAST(NULLIF(regexp_replace(CAST("Trump Response" AS VARCHAR), '%', ''), '') AS DOUBLE) / 100.0 AS tariff_response_rate,

            CAST(NULLIF(regexp_replace(CAST(Population AS VARCHAR), ',', ''), '') AS BIGINT) AS population
          FROM src
        )
        SELECT * FROM cleaned
        WHERE country IS NOT NULL AND country <> '';
        """,
        [str(tariff_csv)],
    )
