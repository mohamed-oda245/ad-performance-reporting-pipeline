"""Validation and loading into DuckDB, KPI queries in SQL."""
from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd

REQUIRED = ["date", "channel", "campaign", "spend", "impressions", "clicks", "conversions", "revenue"]
SQL_DIR = Path(__file__).resolve().parents[2] / "sql"


class ValidationError(ValueError):
    pass


def validate(df: pd.DataFrame) -> pd.DataFrame:
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValidationError(f"missing columns: {missing}")
    out = df[REQUIRED].copy()
    out["date"] = pd.to_datetime(out["date"], errors="raise").dt.date
    for col in ["spend", "impressions", "clicks", "conversions", "revenue"]:
        out[col] = pd.to_numeric(out[col], errors="raise")
        if (out[col] < 0).any():
            raise ValidationError(f"negative values in {col}")
    if (out["clicks"] > out["impressions"]).any():
        raise ValidationError("clicks exceed impressions")
    if out.duplicated(["date", "campaign"]).any():
        raise ValidationError("duplicate (date, campaign) rows")
    return out


def connect(df: pd.DataFrame) -> duckdb.DuckDBPyConnection:
    con = duckdb.connect(":memory:")
    con.register("raw", validate(df))
    con.execute("CREATE TABLE ads AS SELECT * FROM raw")
    return con


def query(con: duckdb.DuckDBPyConnection, name: str) -> pd.DataFrame:
    return con.execute((SQL_DIR / f"{name}.sql").read_text()).df()
