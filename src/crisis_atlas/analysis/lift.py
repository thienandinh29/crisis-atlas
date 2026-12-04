"""Neighborhood Lift: một vùng lân cận có tỷ lệ tiền khủng hoảng cao gấp bao nhiêu lần tỷ lệ nền.

    L_h(x) = [ (1/k) Σ_{j ∈ N_k(x)} y_j^(h) ] / π_h

N_k(x): k láng giềng gần nhất của x trong KHÔNG GIAN GỐC (đã chuẩn hóa, nhân trọng số nhóm), không phải bản chiếu 2D.
Loại khỏi tập láng giềng:
  - cùng nước trong ±exclude_same_country_months tháng (kể cả chính x);
  - cùng làn sóng (nếu x nằm trong một làn sóng trong config);
  - (biến thể nghiêm hơn) mọi nước trong ±strict_window_months tháng;
  - tháng ở pha khủng hoảng / hậu khủng hoảng (không dùng làm láng giềng "bình thường");
  - tháng chưa biết y (cửa sổ tương lai chưa quan sát hết).
Chế độ blind: chỉ dùng láng giềng j với date_j + h <= date_x (kết quả đã biết ở thời điểm x);
π cũng chỉ tính trên các j đó. Chế độ historical: dùng toàn mẫu.
Đây là số liệu MÔ TẢ trong mẫu, không phải điểm dự báo.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from crisis_atlas.config import settings


def sq_dist(Xq: np.ndarray, X: np.ndarray) -> np.ndarray:
    """Bình phương khoảng cách Euclid (float32) giữa các dòng Xq và X."""
    a = Xq.astype(np.float32)
    b = X.astype(np.float32)
    d2 = (a ** 2).sum(1)[:, None] + (b ** 2).sum(1)[None, :] - 2 * a @ b.T
    return np.maximum(d2, 0)


def neighbor_lift(X: np.ndarray, df: pd.DataFrame, y: np.ndarray, phase: np.ndarray, *, mode: str,
                  query: np.ndarray, ks: list[int] | None = None, strict: bool = False) -> pd.DataFrame:
    """Lift cho các dòng `query` (mảng chỉ số). Trả về DataFrame: lift_k{k}, pi, n_cand (theo thứ tự query)."""
    cfg = settings()
    lc = cfg["lift"]
    ks = ks or lc["k_values"]
    h = cfg["labels"]["pre_crisis_horizon_months"]
    m = df["month_idx"].to_numpy()
    country = pd.factorize(df["country"])[0]
    wave = df["wave"].to_numpy()
    in_pool = np.isin(phase, lc["pool_phases"]) & ~np.isnan(y)
    y0 = np.nan_to_num(y)

    d2 = sq_dist(X[query], X)
    kmax = max(ks)
    out = np.full((len(query), len(ks)), np.nan)
    pi_out = np.full(len(query), np.nan)
    n_out = np.zeros(len(query), int)
    for r, i in enumerate(query):
        cand = in_pool.copy()
        if mode == "blind":
            cand &= (m + h) <= m[i]
        pi = y0[cand].mean() if cand.any() else np.nan  # π trước khi loại láng giềng riêng của x
        cand &= ~((country == country[i]) & (np.abs(m - m[i]) <= lc["exclude_same_country_months"]))
        if lc["exclude_same_wave"] and wave[i] != "none":
            cand &= wave != wave[i]
        if strict:
            cand &= np.abs(m - m[i]) > lc["strict_window_months"]
        n = int(cand.sum())
        n_out[r], pi_out[r] = n, pi
        if n < lc["min_neighbors"] or not np.isfinite(pi) or pi <= 0:
            continue
        idx = np.flatnonzero(cand)
        kk = min(kmax, n)
        sel = idx[np.argpartition(d2[r, idx], kk - 1)[:kk]]
        sel = sel[np.argsort(d2[r, sel])]
        for c, k in enumerate(ks):
            out[r, c] = y0[sel[:min(k, kk)]].mean() / pi
    res = pd.DataFrame(out, columns=[f"lift_k{k}" for k in ks])
    res["pi"], res["n_cand"] = pi_out, n_out
    return res


def summarize_over_k(res: pd.DataFrame) -> pd.DataFrame:
    """Lift tại k mặc định, cùng khoảng biến động (min, max) qua các k."""
    cfg = settings()["lift"]
    kcols = [c for c in res.columns if c.startswith("lift_k")]
    s = pd.DataFrame({"lift": res[f"lift_k{cfg['k_default']}"], "lift_lo": res[kcols].min(axis=1),
                      "lift_hi": res[kcols].max(axis=1)})
    return s


def next_onset(df: pd.DataFrame, episodes: pd.DataFrame, k: float) -> pd.DataFrame:
    """Với mỗi dòng: đợt khởi phát kế tiếp trong vòng h tháng của chính nước đó.

    Cột: wave ('' nếu không có đợt), onset_idx (số tháng của khởi phát, -1 nếu không có).
    """
    h = settings()["labels"]["pre_crisis_horizon_months"]
    e = episodes[(episodes.k == k) & (~episodes.pre_window)]
    out = pd.DataFrame({"wave": "", "onset_idx": -1}, index=df.index)
    for c, g in df.groupby("country"):
        on = e[e.country == c].sort_values("onset")
        if on.empty:
            continue
        onset_idx = (on.onset.dt.year * 12 + on.onset.dt.month - 1).to_numpy()
        waves = on.wave.to_numpy()
        mm = g["month_idx"].to_numpy()
        pos = np.searchsorted(onset_idx, mm, side="right")  # đợt đầu tiên có khởi phát > tháng hiện tại
        safe = np.minimum(pos, len(onset_idx) - 1)
        within = (pos < len(onset_idx)) & (onset_idx[safe] - mm <= h)
        out.loc[g.index, "wave"] = np.where(within, waves[safe], "")
        out.loc[g.index, "onset_idx"] = np.where(within, onset_idx[safe], -1)
    return out


def next_onset_wave(df: pd.DataFrame, episodes: pd.DataFrame, k: float) -> pd.Series:
    return next_onset(df, episodes, k)["wave"]
