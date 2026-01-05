from __future__ import annotations

def scenario_tariff_bump(base_rate: float, bump: float = 0.05) -> float:
    """Optional what-if scenario: bump tariff by +5% absolute (0.05)."""
    return max(0.0, min(1.0, base_rate + bump))
