"""FRED: lãi suất Fed, VIX, giá dầu Brent (endpoint CSV công khai, không cần key)."""

from __future__ import annotations

import io

import pandas as pd

from .http import get

URL = "https://fred.stlouisfed.org/graph/fredgraph.csv"


def fetch(series: str, agg: str | None = None) -> pd.DataFrame:
    """Trả về cột date (đầu tháng) và value. Chuỗi ngày được gộp thành trung bình tháng."""
    r = get(URL, params={"id": series, "cosd": "1990-01-01"})
    df = pd.read_csv(io.StringIO(r.text), na_values=["."])
    df.columns = ["date", "value"]
    df["date"] = pd.to_datetime(df["date"])
    df = df.dropna()
    if agg == "mean":
        df = df.set_index("date")["value"].resample("MS").mean().dropna().reset_index()
    return df
