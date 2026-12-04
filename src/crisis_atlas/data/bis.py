"""BIS: tỷ giá hiệu dụng danh nghĩa (NEER) rộng của Mỹ, tháng, từ 1994."""

from __future__ import annotations

import io

import pandas as pd

from .http import get

URL = "https://stats.bis.org/api/v2/data/dataflow/BIS/WS_EER/1.0/{key}"


def fetch(key: str = "M.N.B.US") -> pd.DataFrame:
    r = get(URL.format(key=key), params={"format": "csv"})
    df = pd.read_csv(io.StringIO(r.text))
    out = pd.DataFrame({"date": pd.to_datetime(df["TIME_PERIOD"] + "-01"), "value": df["OBS_VALUE"]})
    return out.dropna().sort_values("date").reset_index(drop=True)


CBS_URL = "https://stats.bis.org/api/v2/data/dataflow/BIS/WS_CBS_PUB/1.0/{key}"


def short_term_claims(iso2: str) -> pd.DataFrame:
    """Yêu cầu quốc tế của các ngân hàng báo cáo BIS đối với một nước, kỳ hạn còn lại ≤ 1 năm.

    Triệu USD, theo quý (date = tháng cuối quý). Thay cho nợ ngoại ngắn hạn của WDI ở những nước
    WDI không có số liệu. Chỉ gồm khoản vay của ngân hàng, hẹp hơn định nghĩa của WDI.
    Khóa: FREQ.L_MEASURE.L_REP_CTY.BANK_TYPE.BASIS.POSITION.INSTR.MATURITY.CURR.SECTOR.CP_COUNTRY
    """
    key = f"Q.S.5A.4R.F.I.A.U.TO1.A.{iso2}"
    r = get(CBS_URL.format(key=key), params={"format": "csv", "startPeriod": "1990-Q1"})
    df = pd.read_csv(io.StringIO(r.text))
    if df.empty:
        return pd.DataFrame(columns=["date", "value"])
    p = pd.PeriodIndex(df["TIME_PERIOD"], freq="Q")
    return pd.DataFrame({"date": p.to_timestamp(how="end").to_period("M").to_timestamp(),
                         "value": df["OBS_VALUE"]}).dropna().sort_values("date").reset_index(drop=True)
