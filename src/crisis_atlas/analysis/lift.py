"""Neighborhood Lift: một vùng lân cận có tỷ lệ tiền khủng hoảng cao gấp bao nhiêu lần tỷ lệ nền.

    L_h(x) = [ (1/k) Σ_{j ∈ N_k(x)} y_j^(h) ] / π_h

N_k(x): k láng giềng gần nhất của x trong KHÔNG GIAN GỐC (đã chuẩn hóa, nhân trọng số nhóm), không phải bản chiếu 2D.
Loại khỏi tập láng giềng:
  - cùng nước trong ±exclude_same_country_months tháng (kể cả chính x);
  - cùng làn sóng (quy tắc `lift.wave_rule`: làn sóng của đợt khởi phát kế tiếp là chính, làn sóng theo lịch là độ nhạy);
  - (biến thể nghiêm hơn) mọi nước trong ±strict_window_months tháng;
  - tháng ở pha khủng hoảng / hậu khủng hoảng (không dùng làm láng giềng "bình thường");
  - tháng chưa biết y (cửa sổ tương lai chưa quan sát hết).
Chế độ blind: chỉ dùng láng giềng j với date_j + h <= date_x (kết quả đã biết ở thời điểm x);
π cũng chỉ tính trên các j đó. Chế độ historical: dùng toàn mẫu.
Đây là số liệu MÔ TẢ trong mẫu, không phải điểm dự báo.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from crisis_atlas.config import settings


def sq_dist(Xq: np.ndarray, X: np.ndarray) -> np.ndarray:
    """Bình phương khoảng cách Euclid (float32) giữa các dòng Xq và X."""
    a = Xq.astype(np.float32)
    b = X.astype(np.float32)
    d2 = (a ** 2).sum(1)[:, None] + (b ** 2).sum(1)[None, :] - 2 * a @ b.T
    return np.maximum(d2, 0)


@dataclass
class LiftContext:
    """Mảng dùng chung cho mọi truy vấn: tháng, nước, làn sóng, tập láng giềng hợp lệ, nhãn."""

    m: np.ndarray
    country: np.ndarray
    wave_q: np.ndarray   # làn sóng của dòng truy vấn
    wave_n: np.ndarray   # làn sóng của dòng khi đóng vai láng giềng
    in_pool: np.ndarray
    y0: np.ndarray
    h: int
    lc: dict


def wave_arrays(df: pd.DataFrame, episodes: pd.DataFrame | None, k: float, mode: str,
                rule: str | None = None) -> tuple[np.ndarray, np.ndarray]:
    """(làn sóng dòng truy vấn, làn sóng dòng khi là láng giềng) theo quy tắc `rule` (mặc định: lift.wave_rule).

    calendar: làn sóng theo lịch của tháng, cho cả hai.
    onset:    nếu dòng có khởi phát kế tiếp trong 12 tháng và đợt đó nằm trong một làn sóng thì lấy làn sóng đó, không thì theo lịch.
              Chế độ blind: dòng truy vấn chỉ dùng làn sóng theo lịch (khởi phát kế tiếp của nó là thông tin tương lai); láng giềng
              dùng làn sóng theo khởi phát vì kết quả của j đã biết ở thời điểm t (j + 12 <= t).
    """
    rule = rule or settings()["lift"]["wave_rule"]
    cal = df["wave"].astype(str).to_numpy()
    if rule == "calendar":
        return cal, cal
    if rule != "onset":
        raise ValueError(f"wave_rule không hợp lệ: {rule}")
    nxt = next_onset(df, episodes, k)["wave"].astype(str).to_numpy()
    event = np.where((nxt != "") & (nxt != "none"), nxt, cal)
    return (event if mode == "historical" else cal), event


def make_context(df: pd.DataFrame, y: np.ndarray, phase: np.ndarray,
                 waves: tuple[np.ndarray, np.ndarray] | None = None) -> LiftContext:
    cfg = settings()
    lc = cfg["lift"]
    wave_q, wave_n = waves if waves is not None else (df["wave"].to_numpy(),) * 2
    return LiftContext(
        m=df["month_idx"].to_numpy(), country=pd.factorize(df["country"])[0], wave_q=wave_q, wave_n=wave_n,
        in_pool=np.isin(phase, lc["pool_phases"]) & ~np.isnan(y), y0=np.nan_to_num(y),
        h=cfg["labels"]["pre_crisis_horizon_months"], lc=lc)


def candidates(ctx: LiftContext, i: int, mode: str, strict: bool = False) -> tuple[np.ndarray, float]:
    """Mặt nạ láng giềng hợp lệ của dòng i và tỷ lệ nền π (tính trước khi loại láng giềng riêng của i).

    Quy tắc duy nhất cho cả Lift và bảng giai đoạn tương tự, để hai nơi không lệch nhau.
    """
    lc = ctx.lc
    cand = ctx.in_pool.copy()
    if mode == "blind":
        cand &= (ctx.m + ctx.h) <= ctx.m[i]
    pi = float(ctx.y0[cand].mean()) if cand.any() else np.nan
    cand &= ~((ctx.country == ctx.country[i]) & (np.abs(ctx.m - ctx.m[i]) <= lc["exclude_same_country_months"]))
    if lc["exclude_same_wave"] and ctx.wave_q[i] != "none":
        cand &= ctx.wave_n != ctx.wave_q[i]
    if strict:
        cand &= np.abs(ctx.m - ctx.m[i]) > lc["strict_window_months"]
    return cand, pi


def neighbor_lift(X: np.ndarray, df: pd.DataFrame, y: np.ndarray, phase: np.ndarray, *, mode: str,
                  query: np.ndarray, ks: list[int] | None = None, strict: bool = False,
                  waves: tuple[np.ndarray, np.ndarray] | None = None) -> pd.DataFrame:
    """Lift cho các dòng `query` (mảng chỉ số). Trả về DataFrame: lift_k{k}, pi, n_cand (theo thứ tự query).

    waves: kết quả của `wave_arrays`; không truyền thì dùng làn sóng theo lịch của `df`.
    """
    ctx = make_context(df, y, phase, waves)
    lc = ctx.lc
    ks = ks or lc["k_values"]
    d2 = sq_dist(X[query], X)
    kmax = max(ks)
    out = np.full((len(query), len(ks)), np.nan)
    pi_out = np.full(len(query), np.nan)
    n_out = np.zeros(len(query), int)
    for r, i in enumerate(query):
        cand, pi = candidates(ctx, i, mode, strict)
        n = int(cand.sum())
        n_out[r], pi_out[r] = n, pi
        if n < lc["min_neighbors"] or not np.isfinite(pi) or pi <= 0:
            continue
        idx = np.flatnonzero(cand)
        kk = min(kmax, n)
        sel = idx[np.argpartition(d2[r, idx], kk - 1)[:kk]]
        sel = sel[np.argsort(d2[r, sel])]
        for c, k in enumerate(ks):
            out[r, c] = ctx.y0[sel[:min(k, kk)]].mean() / pi
    res = pd.DataFrame(out, columns=[f"lift_k{k}" for k in ks])
    res["pi"], res["n_cand"] = pi_out, n_out
    return res


def analogs(X: np.ndarray, df: pd.DataFrame, y: np.ndarray, phase: np.ndarray, i: int, *, mode: str,
            n: int = 5, strict: bool = False, waves: tuple[np.ndarray, np.ndarray] | None = None) -> pd.DataFrame:
    """n giai đoạn lịch sử gần nhất với dòng i trong không gian gốc, chỉ từ các giai đoạn đã biết kết quả.

    Cùng quy tắc loại láng giềng như Lift. Cột: row (chỉ số dòng), distance, y (1 = có khởi phát trong 12 tháng sau).
    """
    ctx = make_context(df, y, phase, waves)
    cand, _ = candidates(ctx, i, mode, strict)
    idx = np.flatnonzero(cand)
    if len(idx) == 0:
        return pd.DataFrame(columns=["row", "distance", "y"])
    d2 = sq_dist(X[[i]], X[idx])[0]
    order = np.argsort(d2)[:n]
    return pd.DataFrame({"row": idx[order], "distance": np.sqrt(d2[order]), "y": ctx.y0[idx[order]]})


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
