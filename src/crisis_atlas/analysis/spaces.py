"""Không gian đặc trưng: biến đổi, chuẩn hóa (đóng băng được), trọng số nhóm bằng nhau.

Quy trình cho một không gian (B, C, D, G, ...):
  bảng quốc gia–tháng -> biến đổi (asinh/log1p cho biến đuôi dày) -> z-score -> cắt ±zscore_clip
  -> nhân mỗi cột với 1/sqrt(số cột trong nhóm) để mỗi nhóm đóng góp như nhau.

Scaler được fit trên một tập dòng cho trước:
  Historical Atlas: toàn bộ lịch sử.  Blind Replay: chỉ các tháng <= calibration_end, rồi đóng băng.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from crisis_atlas.config import PROCESSED_DIR, settings

PHASES = ["normal", "pre", "crisis", "post"]


def load_dataset() -> pd.DataFrame:
    """Bảng đặc trưng + nhãn của 12 nước chính, mỗi dòng một quốc gia–tháng, sắp theo (nước, tháng)."""
    cfg = settings()
    panel = pd.read_csv(PROCESSED_DIR / "panel.csv", parse_dates=["date"])
    labels = pd.read_csv(PROCESSED_DIR / "labels.csv", parse_dates=["date"])
    df = panel.merge(labels, on=["date", "country"], how="inner", validate="one_to_one")
    df = df[df.country.isin(cfg["countries"])]
    df = df.sort_values(["country", "date"]).reset_index(drop=True)
    df["month_idx"] = df.date.dt.year * 12 + df.date.dt.month - 1
    df["wave"] = df.date.map(lambda d: wave_of_month(d, cfg["waves"]))
    return df


def wave_of_month(d: pd.Timestamp, waves: dict) -> str:
    for name, w in waves.items():
        if pd.Timestamp(w["start"] + "-01") <= d <= pd.Timestamp(w["end"] + "-01"):
            return name
    return "none"


def feature_columns(groups: list[str] | None = None) -> list[str]:
    g = settings()["features"]["groups"]
    names = groups or list(g)
    cols: list[str] = []
    for n in names:
        cols += [c for c in g[n] if c not in cols]
    return cols


def transform(df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    """Biến đổi theo config; cột không khai báo giữ nguyên."""
    tf = settings()["features"]["transforms"]
    out = pd.DataFrame(index=df.index)
    for c in cols:
        x = df[c].astype(float)
        spec = tf.get(c, {})
        if "asinh_scale" in spec:
            x = np.arcsinh(x / spec["asinh_scale"])
        if spec.get("log1p"):
            x = np.log1p(x)
        out[c] = x
    return out


@dataclass
class Scaler:
    """z-score chung (pooled) hoặc theo từng nước, kèm cắt ±clip. Chỉ nhớ mean/std của tập fit."""

    mean: pd.DataFrame | pd.Series
    std: pd.DataFrame | pd.Series
    clip: float
    per_country: bool

    @classmethod
    def fit(cls, df: pd.DataFrame, cols: list[str], mask: np.ndarray | pd.Series | None = None,
            per_country: bool = False) -> Scaler:
        x = transform(df, cols)
        sel = np.ones(len(df), bool) if mask is None else np.asarray(mask, bool)
        clip = float(settings()["features"]["zscore_clip"])
        if per_country:
            g = x[sel].groupby(df.loc[sel, "country"])
            mean, std = g.mean(), g.std(ddof=0)
        else:
            mean, std = x[sel].mean(), x[sel].std(ddof=0)
        std = std.where(std > 1e-12, 1.0)
        return cls(mean, std, clip, per_country)

    def transform(self, df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
        x = transform(df, cols)
        if self.per_country:
            m = self.mean.reindex(df.country).to_numpy()
            s = self.std.reindex(df.country).to_numpy()
            z = (x[cols].to_numpy() - m[:, [list(self.mean.columns).index(c) for c in cols]]) / \
                s[:, [list(self.std.columns).index(c) for c in cols]]
            z = pd.DataFrame(z, index=df.index, columns=cols)
        else:
            z = (x - self.mean[cols]) / self.std[cols]
        return z.clip(-self.clip, self.clip)


def space_matrix(z: pd.DataFrame, space: str) -> tuple[np.ndarray, list[str]]:
    """Ghép các nhóm của `space`, mỗi nhóm trọng số bằng nhau. Trả về (X, tên cột)."""
    cfg = settings()["features"]
    cols_out: list[str] = []
    parts = []
    for gname in cfg["spaces"][space]:
        cols = cfg["groups"][gname]
        parts.append(z[cols].to_numpy() / np.sqrt(len(cols)))
        cols_out += [f"{gname}:{c}" for c in cols]
    return np.hstack(parts), cols_out


def space_columns(space: str) -> list[str]:
    cfg = settings()["features"]
    return feature_columns(cfg["spaces"][space])


def calibration_mask(df: pd.DataFrame) -> np.ndarray:
    end = pd.Timestamp(settings()["period"]["calibration_end"] + "-01")
    return (df.date <= end).to_numpy()
