"""IMF (API SDMX mới): tỷ giá nội tệ/USD (ER) và dự trữ ngoại hối không gồm vàng (IL), theo tháng."""

from __future__ import annotations

import io

import pandas as pd

from .http import get

BASE = "https://api.imf.org/external/sdmx/2.1/data/IMF.STA,{flow}/{key}"
CSV = "application/vnd.sdmx.data+csv;version=1.0.0"


def _fetch(flow: str, key: str) -> pd.DataFrame:
    r = get(BASE.format(flow=flow, key=key), params={"startPeriod": "1990-01"}, accept=CSV)
    df = pd.read_csv(io.StringIO(r.text))
    if df.empty:
        return pd.DataFrame(columns=["date", "value"])
    t = df["TIME_PERIOD"].astype(str).str.replace("-M", "-", regex=False)
    return pd.DataFrame({"date": pd.to_datetime(t + "-01"), "value": df["OBS_VALUE"]}).dropna()


def fx_rate(country: str, kind: str = "EOP_RT") -> pd.DataFrame:
    """kind: EOP_RT (cuối kỳ) hoặc PA_RT (trung bình kỳ). Đơn vị: nội tệ/USD."""
    return _fetch("ER", f"{country}.XDC_USD.{kind}.M")


def reserves_usd(country: str) -> pd.DataFrame:
    """Dự trữ không gồm vàng, USD (IL, RXF11_REVS)."""
    return _fetch("IL", f"{country}.RXF11_REVS.USD.M")
