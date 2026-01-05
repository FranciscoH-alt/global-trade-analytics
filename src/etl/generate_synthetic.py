from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path
import numpy as np
import pandas as pd

def _load_countries(tariff_csv: Path) -> list[str]:
    df = pd.read_csv(tariff_csv, sep=";", dtype=str)
    countries = (
        df["Country"]
        .astype(str)
        .str.replace(r"\*", "", regex=True)   # remove trailing * like "Australia*"
        .str.strip()
        .dropna()
        .unique()
        .tolist()
    )
    # Keep it manageable and realistic
    return countries[:120] if len(countries) > 120 else countries

def generate_import_lines(
    output_csv: Path,
    tariff_csv: Path,
    n: int = 50_000,
    days_back: int = 180,
) -> None:
    rng = np.random.default_rng(42)
    output_csv.parent.mkdir(parents=True, exist_ok=True)

    countries = _load_countries(tariff_csv)
    if not countries:
        raise RuntimeError("No countries found in tariff_population.csv")

    # Simple suppliers (name + country). Tableau only needs a believable set.
    supplier_names = [
        "Global Components Co", "NorthStar Metals", "EuroParts GmbH", "Pacific Textiles",
        "Maple Plastics", "Iberia Tools", "Precision Manufacturing", "TradeBridge Ltd",
        "Prime Logistics Supplier", "Vertex Industrial"
    ]

    end = date.today()
    start = end - timedelta(days=days_back)
    all_days = pd.date_range(start=start, end=end, freq="D")

    incoterms = ["FOB", "CIF", "EXW"]
    modes = ["Ocean", "Air", "Truck"]
    hs6_pool = [f"{v:06d}" for v in rng.integers(100000, 999999, size=120)]

    supplier_country = rng.choice(countries, size=n, replace=True)
    supplier_name = rng.choice(supplier_names, size=n, replace=True)

    df = pd.DataFrame({
        "entry_id": [f"E{rng.integers(10_000_000, 99_999_999)}" for _ in range(n)],
        "import_date": rng.choice(all_days, size=n),
        "supplier_name": supplier_name,
        "supplier_country": supplier_country,
        "hs6": rng.choice(hs6_pool, size=n),
        "incoterm": rng.choice(incoterms, size=n),
        "mode": rng.choice(modes, size=n),
        "quantity": rng.integers(1, 2000, size=n),
        "unit_price": (rng.lognormal(mean=2.5, sigma=0.8, size=n)).round(2),
        "currency": "USD",
    })

    noise = rng.normal(loc=1.0, scale=0.05, size=n).clip(0.8, 1.2)
    df["customs_value_usd"] = (df["quantity"] * df["unit_price"] * noise).round(2)

    # Small amount of "dirty" data for compliance flags
    df.loc[rng.random(n) < 0.01, "hs6"] = None
    df.loc[rng.random(n) < 0.005, "quantity"] = 0

    df.to_csv(output_csv, index=False)
