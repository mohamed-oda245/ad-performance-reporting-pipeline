"""Seeded synthetic ad-platform data.

All numbers are generated, not real. Three channels, several campaigns,
daily rows, weekday seasonality, and a few deliberately injected anomalies
so the anomaly detector has something known to find.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

CHANNELS = {
    # channel: (base CPC, base CTR, base conversion rate, avg order value)
    "meta": (0.55, 0.011, 0.028, 42.0),
    "google": (0.95, 0.032, 0.041, 55.0),
    "tiktok": (0.32, 0.007, 0.015, 36.0),
}
CAMPAIGNS_PER_CHANNEL = 3

# (channel index-free name, campaign number, day offset, field, multiplier)
INJECTED = [
    ("meta", 1, 40, "spend", 3.2),        # budget runaway
    ("google", 2, 62, "spend", 0.1),        # campaign paused by mistake
    ("tiktok", 3, 75, "clicks", 0.2),      # delivery drop
]


def generate(start: str = "2026-01-01", days: int = 120, seed: int = 7) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    dates = pd.date_range(start, periods=days, freq="D")
    rows = []
    for channel, (cpc, ctr, cvr, aov) in CHANNELS.items():
        for n in range(1, CAMPAIGNS_PER_CHANNEL + 1):
            scale = rng.uniform(0.6, 1.6)
            daily_budget = 120 * scale
            for i, d in enumerate(dates):
                weekday = 1.15 if d.dayofweek in (4, 5) else 1.0
                trend = 1 + 0.002 * i
                spend = max(5.0, rng.normal(daily_budget, daily_budget * 0.06)) * weekday
                cpc_d = cpc * rng.normal(1.0, 0.05) * trend
                clicks = int(spend / cpc_d)
                impressions = int(clicks / (ctr * rng.normal(1.0, 0.05)))
                conversions = int(rng.binomial(max(clicks, 1), min(cvr * rng.normal(1.0, 0.08), 0.5)))
                rows.append(
                    {
                        "date": d.date().isoformat(),
                        "channel": channel,
                        "campaign": f"{channel}_campaign_{n}",
                        "spend": round(spend, 2),
                        "impressions": impressions,
                        "clicks": clicks,
                        "conversions": conversions,
                        "revenue": round(conversions * aov * rng.normal(1.0, 0.1), 2),
                    }
                )
    df = pd.DataFrame(rows)
    for channel, n, offset, field, mult in INJECTED:
        if offset >= days:
            continue
        mask = (df.campaign == f"{channel}_campaign_{n}") & (df.date == dates[offset].date().isoformat())
        df.loc[mask, field] = (df.loc[mask, field] * mult).round(2) if field == "spend" else (df.loc[mask, field] * mult).astype(int)
    return df


def injected_anomalies(start: str = "2026-01-01", days: int = 120) -> list[tuple[str, str]]:
    base = pd.Timestamp(start)
    return [(f"{c}_campaign_{n}", (base + pd.Timedelta(days=o)).date().isoformat()) for c, n, o, _, _ in INJECTED if o < days]
