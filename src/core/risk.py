from __future__ import annotations
import pandas as pd

RISKY_COUNTRIES = {"China", "Russia", "Iran"}

def compute_supplier_risk(supplier_monthly: pd.DataFrame) -> pd.DataFrame:
    """
    Expected columns:
      month, supplier_name, supplier_country,
      total_customs_value_usd, total_duty_estimated_usd,
      avg_effective_tariff_rate, flag_rate

    Output:
      adds risk_score (0-100)
    """
    df = supplier_monthly.copy()

    tariff_norm = (df["avg_effective_tariff_rate"].clip(0, 0.50) / 0.50).fillna(0.0)
    risky_country = df["supplier_country"].isin(RISKY_COUNTRIES).astype(float)

    score_0_1 = (
        0.55 * df["flag_rate"].fillna(0.0).clip(0, 1) +
        0.30 * tariff_norm +
        0.15 * risky_country
    )

    df["risk_score"] = (score_0_1 * 100).round(1)
    return df
