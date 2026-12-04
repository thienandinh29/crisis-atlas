"""Dữ liệu cho module 4 (Crisis Fingerprint): cắt quanh thời điểm khởi phát của từng đợt (thời gian sự kiện).

Mỗi đợt EMP (ngưỡng 3σ, khởi phát trong cửa sổ) cho một đoạn từ −before đến +after tháng quanh khởi phát;
các đợt được nhóm theo làn sóng trong config (đợt ngoài mọi làn sóng vào nhóm "none").
Giá trị là z-score chung (chuẩn hóa trên toàn lịch sử, chế độ Historical) nên so sánh được giữa các ô.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from crisis_atlas.config import PROCESSED_DIR, settings

from .spaces import Scaler, feature_columns, load_dataset

CHANNELS = ["E_fed_rate", "E_usd_strength", "E_risk_aversion", "E_oil", "E_geopolitics"]
SINGLE_METRICS = {
    "emp_ratio": "EMP so với ngưỡng 3σ (1 = chạm ngưỡng)",
    "credit_growth": "Tăng tín dụng (z)", "inflation": "Lạm phát (z)", "current_account": "Vãng lai/GDP (z)",
    "reserves_months_imports": "Dự trữ, tháng nhập khẩu (z)", "reserves_chg_12m_lag1": "Δ dự trữ 12 tháng (z)",
    "fx_chg_12m_lag1": "Δ tỷ giá 12 tháng (z)",
    "PC1": "PC1 của bản đồ (historical)", "PC2": "PC2 của bản đồ (historical)", "lift": "Neighborhood Lift (historical)",
}


def build_metric_frame() -> pd.DataFrame:
    """Bảng quốc gia–tháng: z-score của các đặc trưng, EMP/ngưỡng, PC1, PC2 và Lift (historical)."""
    df = load_dataset()
    cols = feature_columns(["C", "V", "R"])
    z = Scaler.fit(df, cols).transform(df, cols)
    out = df[["date", "country", "month_idx", "wave"]].copy()
    for c in cols:
        out[c] = z[c].to_numpy()
    out["emp_ratio"] = (df["emp"] / df["thr_3s"]).to_numpy()
    ss = pd.read_csv(PROCESSED_DIR / "state_space_historical.csv", parse_dates=["date"])[["date", "country", "PC1", "PC2", "lift"]]
    return out.merge(ss, on=["date", "country"], how="left", validate="one_to_one")


def event_windows(frame: pd.DataFrame, episodes: pd.DataFrame, k: float = 3.0, before: int | None = None,
                  after: int | None = None) -> pd.DataFrame:
    """Dạng dài: episode, wave, country, onset, rel (−before..+after) và các cột metric."""
    ew = settings()["event_window"]
    before = ew["before"] if before is None else -abs(before)
    after = ew["after"] if after is None else after
    metric_cols = [c for c in frame.columns if c not in ("date", "country", "month_idx", "wave")]
    e = episodes[(episodes.k == k) & (~episodes.pre_window) & episodes.country.isin(frame.country.unique())]
    parts = []
    for _, ep in e.iterrows():
        onset_idx = ep.onset.year * 12 + ep.onset.month - 1
        g = frame[frame.country == ep.country].set_index("month_idx")
        rel = np.arange(before, after + 1)
        w = g.reindex(onset_idx + rel)[metric_cols].reset_index(drop=True)
        w.insert(0, "rel", rel)
        w.insert(0, "onset", ep.onset)
        w.insert(0, "country", ep.country)
        w.insert(0, "wave", ep.wave)
        w.insert(0, "episode", f"{ep.country} {ep.onset:%Y-%m}")
        parts.append(w)
    return pd.concat(parts, ignore_index=True)


def buildup_table(win: pd.DataFrame, channels: list[str] = CHANNELS) -> pd.DataFrame:
    """Áp lực ngoại lực tổng hợp (trung bình z của 5 kênh) theo làn sóng: xa (−24..−13), gần (−12..−1), sát khởi phát (−3..0)."""
    w = win.copy()
    w["pressure"] = w[channels].mean(axis=1)
    rows = []
    for wave, g in w.groupby("wave"):
        def avg(a, b, g=g):
            return g[(g.rel >= a) & (g.rel <= b)].groupby("episode")["pressure"].mean().mean()
        far, near, at0 = avg(-24, -13), avg(-12, -1), avg(-3, 0)
        rows.append({"wave": wave, "n_episodes": g.episode.nunique(), "xa_-24..-13": far, "gan_-12..-1": near,
                     "sat_-3..0": at0, "tang_xa_den_gan": near - far})
    return pd.DataFrame(rows)
