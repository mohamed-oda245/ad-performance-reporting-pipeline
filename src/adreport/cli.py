"""Command line entry point: python -m adreport [--csv FILE] [--out DIR]."""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from . import anomaly, report, store, synth


def run(csv: str | None, out: str) -> dict:
    df = pd.read_csv(csv) if csv else synth.generate()
    out_dir = Path(out)
    out_dir.mkdir(parents=True, exist_ok=True)
    if not csv:
        df.to_csv(out_dir / "synthetic_ads.csv", index=False)
    con = store.connect(df)
    kpis = store.query(con, "channel_kpis")
    weekly = store.query(con, "weekly_trend")
    daily = store.query(con, "campaign_daily")
    anoms = anomaly.detect(daily)
    anoms["date"] = anoms["date"].astype(str)
    kpis.to_csv(out_dir / "channel_kpis.csv", index=False)
    anoms.to_csv(out_dir / "anomalies.csv", index=False)
    (out_dir / "report.html").write_text(report.render(kpis, weekly, anoms), encoding="utf-8")
    return {"rows": len(df), "anomalies": len(anoms), "out": str(out_dir)}


def main() -> None:
    p = argparse.ArgumentParser(description="Ad performance report from a CSV (or synthetic data).")
    p.add_argument("--csv", help="input CSV with the documented columns; omit to use synthetic data")
    p.add_argument("--out", default="out")
    a = p.parse_args()
    print(run(a.csv, a.out))
