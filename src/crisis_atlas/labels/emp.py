"""Chỉ số áp lực ngoại hối (EMP), các đợt khủng hoảng và pha.

    EMP_t = Δe_t / e_{t-1} − (σ_e / σ_r) · Δr_t / r_{t-1}

e: tỷ giá nội tệ/USD cuối kỳ (tăng = mất giá); r: dự trữ không gồm vàng (USD).
σ_e, σ_r, và trung bình/độ lệch chuẩn của chính EMP đều tính RIÊNG TỪNG NƯỚC trên giai đoạn
hiệu chỉnh [period.start, calibration_end], không phụ thuộc dữ liệu sau đó.

Đợt: tháng có EMP > mean_cal + k·sd_cal (một phía). Hai tháng vượt ngưỡng cách nhau < merge_gap
tháng thì cùng một đợt; tháng vượt ngưỡng đầu tiên là khởi phát, tháng vượt ngưỡng cuối là kết thúc.

Pha (ưu tiên từ trên xuống): crisis (khởi phát..kết thúc) > post (post_months tháng sau kết thúc)
> pre (có khởi phát trong horizon tháng tới) > normal.
y_h = 1 nếu có khởi phát trong (t, t+h]; NaN nếu cửa sổ (t, t+h] vượt quá tháng cuối dữ liệu.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from crisis_atlas.config import settings
from crisis_atlas.features.panel import read_raw


def month_index(ts: pd.Series | pd.DatetimeIndex) -> np.ndarray:
    """Số tháng liên tục (năm*12 + tháng) để so khoảng cách giữa các tháng."""
    t = pd.DatetimeIndex(ts)
    return (t.year * 12 + t.month - 1).to_numpy()


# ---------------------------------------------------------------- EMP


@dataclass
class EmpParams:
    sigma_e: float
    sigma_r: float
    mean: float
    sd: float

    def threshold(self, k: float) -> float:
        return self.mean + k * self.sd


def emp_series(fx: pd.Series, rs: pd.Series, sigma_e: float, sigma_r: float) -> pd.Series:
    """EMP với σ cho trước. fx, rs là chuỗi theo tháng (chỉ số = đầu tháng)."""
    de = fx.pct_change()
    dr = rs.pct_change()
    return de - (sigma_e / sigma_r) * dr


def calibrate(fx: pd.Series, rs: pd.Series, cal_start: str, cal_end: str) -> EmpParams:
    """σ_e, σ_r rồi mean/sd của EMP, tất cả chỉ trên [cal_start, cal_end]."""
    de, dr = fx.pct_change(), rs.pct_change()
    win = slice(cal_start, cal_end)
    sigma_e, sigma_r = de.loc[win].std(), dr.loc[win].std()
    emp = emp_series(fx, rs, sigma_e, sigma_r)
    return EmpParams(float(sigma_e), float(sigma_r), float(emp.loc[win].mean()), float(emp.loc[win].std()))


# ---------------------------------------------------------------- đợt


def find_episodes(exceed: pd.Series, merge_gap: int) -> list[dict]:
    """Gộp các tháng vượt ngưỡng thành đợt. exceed: Series bool theo tháng, chỉ số = đầu tháng."""
    months = exceed.index[exceed.to_numpy()]
    if len(months) == 0:
        return []
    idx = month_index(months)
    eps, start = [], 0
    for i in range(1, len(idx) + 1):
        if i == len(idx) or idx[i] - idx[i - 1] >= merge_gap:
            eps.append({"onset": months[start], "end": months[i - 1], "n_exceed": i - start})
            start = i
    return eps


def label_months(index: pd.DatetimeIndex, episodes: list[dict], post_months: int, horizon: int,
                 last_obs: pd.Timestamp) -> pd.DataFrame:
    """Pha, mã đợt và y_h cho từng tháng trong `index`."""
    idx = month_index(index)
    phase = np.full(len(index), "normal", dtype=object)
    ep_id = np.full(len(index), -1, dtype=int)
    y = np.zeros(len(index))
    onsets = np.array([month_index([e["onset"]])[0] for e in episodes]) if episodes else np.array([], dtype=int)
    ends = np.array([month_index([e["end"]])[0] for e in episodes]) if episodes else np.array([], dtype=int)

    # Ba lượt, ưu tiên tăng dần: pre < post < crisis (lượt sau ghi đè lượt trước).
    for o in onsets:  # pre: có khởi phát trong (t, t+horizon]; y_h tính độc lập với pha
        in_pre = (idx >= o - horizon) & (idx < o)
        phase[in_pre] = "pre"
        y[in_pre] = 1
    for e in ends:
        phase[(idx > e) & (idx <= e + post_months)] = "post"
    for k, (o, e) in enumerate(zip(onsets, ends, strict=True)):
        inside = (idx >= o) & (idx <= e)
        phase[inside] = "crisis"
        ep_id[inside] = k

    last_idx = month_index([last_obs])[0]
    y_h = pd.Series(y, index=index)
    y_h[idx + horizon > last_idx] = np.nan  # cửa sổ tương lai chưa quan sát hết
    return pd.DataFrame({"phase": phase, "episode_id": ep_id, "y_h": y_h.to_numpy()}, index=index)


# ---------------------------------------------------------------- ghép cho mọi nước


def build_labels(k: float) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Trả về (nhãn từng quốc gia–tháng, danh sách đợt, tham số hiệu chỉnh) cho ngưỡng k·σ."""
    cfg = settings()
    emp_cfg = cfg["labels"]["emp"]
    start, cal_end = cfg["period"]["start"], cfg["period"]["calibration_end"]
    last_obs = pd.Timestamp(cfg["period"]["end"] + "-01")
    h = cfg["labels"]["pre_crisis_horizon_months"]
    countries = list(cfg["countries"]) + list(cfg["illustrative_cases"])

    def wide(name: str) -> pd.DataFrame:
        return read_raw(name).pivot(index="date", columns="country", values="value").sort_index()

    fx, rs = wide(emp_cfg["fx_series"]), wide(emp_cfg["reserves_series"])
    fx, rs = fx.loc[:last_obs], rs.loc[:last_obs]
    window = pd.date_range(start + "-01", last_obs, freq="MS")
    # Dò đợt từ 1994-01 để thấy đợt bắt đầu ngay trước cửa sổ (vd. Mexico 12/1994) mà pha vẫn phủ vào 1995.
    # Đợt có khởi phát trước `start` được đánh dấu pre_window và không tính vào số đợt nghiên cứu.
    detect = pd.date_range("1994-01-01", last_obs, freq="MS")

    label_rows, episode_rows, param_rows = [], [], []
    for c in countries:
        p = calibrate(fx[c], rs[c], start, cal_end)
        emp = emp_series(fx[c], rs[c], p.sigma_e, p.sigma_r).reindex(detect)
        thr = p.threshold(k)
        exceed = emp > thr
        eps = find_episodes(exceed, emp_cfg["merge_gap_months"])
        lab = label_months(window, eps, emp_cfg["post_crisis_exclusion_months"], h, last_obs)
        lab.insert(0, "country", c)
        lab["emp"] = emp.reindex(window).to_numpy()
        lab["threshold"] = thr
        lab["exceed"] = exceed.reindex(window).to_numpy()
        label_rows.append(lab.rename_axis("date").reset_index())
        for n, e in enumerate(eps):
            span = emp.loc[e["onset"]:e["end"]]
            episode_rows.append({
                "country": c, "k": k, "episode": n, "onset": e["onset"], "end": e["end"],
                "n_exceed_months": e["n_exceed"],
                "length_months": (e["end"].year - e["onset"].year) * 12 + e["end"].month - e["onset"].month + 1,
                "peak_emp": span.max(), "peak_month": span.idxmax(),
                "pre_window": e["onset"] < pd.Timestamp(start + "-01"),
                "in_calibration": e["onset"] <= pd.Timestamp(cal_end + "-01"),
                "wave": _wave_of(e["onset"], cfg["waves"]),
            })
        param_rows.append({"country": c, "sigma_e": p.sigma_e, "sigma_r": p.sigma_r, "emp_mean": p.mean,
                           "emp_sd": p.sd, "threshold": thr, "k": k})
    return (pd.concat(label_rows, ignore_index=True), pd.DataFrame(episode_rows), pd.DataFrame(param_rows))


def _wave_of(onset: pd.Timestamp, waves: dict) -> str:
    for name, w in waves.items():
        if pd.Timestamp(w["start"] + "-01") <= onset <= pd.Timestamp(w["end"] + "-01"):
            return name
    return "none"
