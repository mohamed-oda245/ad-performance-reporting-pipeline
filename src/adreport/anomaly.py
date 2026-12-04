"""Robust anomaly detection on daily campaign metrics.

Uses a rolling median and MAD (median absolute deviation) of the previous
`window` days, so a single spike does not hide itself by inflating the baseline.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

METRICS = ["spend", "clicks", "conversions"]


def robust_z(series: pd.Series, window: int = 14, min_periods: int = 7) -> pd.Series:
    past = series.shift(1)
    med = past.rolling(window, min_periods=min_periods).median()
    mad = (past - med).abs().rolling(window, min_periods=min_periods).median()
    # Floor the scale: 8% of the median, and sqrt(median) (Poisson noise of a count),
    # so quiet stretches and small counts do not produce huge scores from ordinary noise.
    scale = np.maximum.reduce([1.4826 * mad, 0.08 * med.abs(), np.sqrt(med.abs())])
    scale = pd.Series(scale, index=series.index).replace(0, np.nan)
    return (series - med) / scale


def detect(daily: pd.DataFrame, threshold: float = 5.0, window: int = 14) -> pd.DataFrame:
    """Return one row per flagged (campaign, date, metric)."""
    found = []
    for campaign, g in daily.sort_values("date").groupby("campaign"):
        g = g.reset_index(drop=True)
        for metric in METRICS:
            z = robust_z(g[metric].astype(float), window=window)
            hit = z.abs() >= threshold
            for i in g.index[hit.fillna(False)]:
                found.append(
                    {
                        "campaign": campaign,
                        "date": g.loc[i, "date"],
                        "metric": metric,
                        "value": float(g.loc[i, metric]),
                        "z": round(float(z[i]), 1),
                    }
                )
    cols = ["campaign", "date", "metric", "value", "z"]
    return pd.DataFrame(found, columns=cols).sort_values(["date", "campaign"]).reset_index(drop=True)
