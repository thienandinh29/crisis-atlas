"""Nạp dữ liệu đã dựng (data/processed, reports) cho app và hình. Không phụ thuộc streamlit."""

from __future__ import annotations

import pandas as pd

from crisis_atlas.config import PROCESSED_DIR, ROOT, settings

# Tên kênh hiển thị (tiếng Việt) theo khóa trong config `transmission_channels`.
CHANNEL_LABELS = {
    "fed_rate": "Fed × nợ ngắn hạn/dự trữ",
    "usd_strength": "USD mạnh × nợ ngắn hạn/dự trữ",
    "risk_aversion": "VIX × mở cửa tài khoản vốn",
    "oil": "Giá dầu × nhập khẩu ròng nhiên liệu",
    "geopolitics": "Rủi ro địa chính trị (GPR nước)",
}
CHANNEL_UNITS = {
    "fed_rate": "Δ lãi suất Fed (điểm %) × nợ NH/dự trữ (%)",
    "usd_strength": "Δlog NEER USD × nợ NH/dự trữ (%)",
    "risk_aversion": "VIX × chỉ số Chinn–Ito",
    "oil": "Δlog Brent × (NK − XK nhiên liệu)/GDP",
    "geopolitics": "GPR riêng từng nước (không nhân)",
}


def core_countries() -> list[str]:
    return list(settings()["countries"])


def country_names() -> dict[str, str]:
    return {c: v["name_vi"] for c, v in settings()["countries"].items()}


def load_panel() -> pd.DataFrame:
    p = pd.read_csv(PROCESSED_DIR / "panel.csv", parse_dates=["date"])
    return p[p.country.isin(core_countries())]


def load_spectrum() -> pd.DataFrame:
    return pd.read_csv(PROCESSED_DIR / "force_spectrum.csv", parse_dates=["date"])


def load_episodes(k: float = 3.0) -> pd.DataFrame:
    """Các đợt có khởi phát trong cửa sổ nghiên cứu, 12 nước chính."""
    e = pd.read_csv(ROOT / "reports" / "emp_episodes.csv", parse_dates=["onset", "end", "peak_month"])
    return e[(e.k == k) & (~e.pre_window) & e.country.isin(core_countries())].reset_index(drop=True)


def onset_counts(episodes: pd.DataFrame, months: pd.DatetimeIndex) -> pd.Series:
    return episodes.groupby("onset").size().reindex(months, fill_value=0)


def exposure_matrix(panel: pd.DataFrame, channel: str) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Ngoại lực hiệu dụng của một kênh: (z-score, giá trị thô, phơi nhiễm) dạng nước × tháng.

    z-score chuẩn hóa chung cho mọi nước và mọi tháng của kênh đó (nên so sánh được giữa các hàng).
    """
    col = f"E_{channel}"
    raw = panel.pivot(index="country", columns="date", values=col).reindex(core_countries())
    z = (raw - raw.stack().mean()) / raw.stack().std()
    exp_col = settings()["transmission_channels"][channel]["exposure"]
    expo = (panel.pivot(index="country", columns="date", values=exp_col).reindex(core_countries())
            if exp_col else pd.DataFrame(1.0, index=raw.index, columns=raw.columns))
    return z, raw, expo


def month_options() -> list[str]:
    cfg = settings()["period"]
    return [d.strftime("%Y-%m") for d in pd.date_range(cfg["start"] + "-01", cfg["end"] + "-01", freq="MS")]
