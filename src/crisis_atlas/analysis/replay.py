"""Blind Replay: mọi thứ người xem thấy ở tháng t chỉ dùng thông tin có đến hết tháng t.

Nguyên tắc (xem CLAUDE.md):
- bản đồ dùng PCA và chuẩn hóa fit đến hết 2005 rồi đóng băng (chế độ blind);
- hàm `history` và `map_view` chỉ trả về dòng có date <= t; pha của tháng j chỉ hiện khi đã biết kết quả (j + 12 <= t);
- các giai đoạn tương tự chỉ lấy từ tháng đã biết kết quả (month_j + 12 <= month_t), cùng quy tắc loại láng giềng như Lift;
- phần tương lai (nhãn, đợt khủng hoảng kế tiếp, chuỗi sau t) chỉ có trong `reveal`, gọi sau khi người xem đã trả lời.
Không có dữ liệu theo từng phiên bản công bố nên đây là pseudo-real-time.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from crisis_atlas.config import PROCESSED_DIR, ROOT, settings

from .fingerprint import CHANNELS
from .lift import analogs, next_onset, wave_arrays
from .pca import run_pca
from .spaces import Scaler, calibration_mask, load_dataset

HISTORY_MONTHS = 60
HORIZON = 12


@dataclass
class ReplayData:
    df: pd.DataFrame            # bảng quốc gia–tháng + nhãn (12 nước)
    X: np.ndarray               # không gian D đã chuẩn hóa/đóng băng (blind), cùng thứ tự dòng với df
    coords: pd.DataFrame        # PC1.. của bản đồ blind
    lift: pd.DataFrame          # Lift blind (từ 2006), cùng thứ tự dòng
    forces_z: pd.DataFrame      # z của 5 kênh ngoại lực theo scaler đóng băng
    fxr: pd.DataFrame           # tỷ giá, dự trữ theo tháng
    episodes: pd.DataFrame
    waves: tuple[np.ndarray, np.ndarray]  # làn sóng (truy vấn, láng giềng) theo lift.wave_rule ở chế độ blind


def load_replay_data() -> ReplayData:
    df = load_dataset()
    run = run_pca(df, "blind", settings()["features"]["main_space"])
    ss = pd.read_csv(PROCESSED_DIR / "state_space_blind.csv", parse_dates=["date"])
    lift = df[["date", "country"]].merge(ss[["date", "country", "lift", "lift_lo", "lift_hi", "pi", "n_cand"]],
                                         on=["date", "country"], how="left", validate="one_to_one")
    forces = Scaler.fit(df, CHANNELS, mask=calibration_mask(df)).transform(df, CHANNELS)
    fxr = pd.read_csv(PROCESSED_DIR / "fx_reserves.csv", parse_dates=["date"])
    episodes = pd.read_csv(ROOT / "reports" / "emp_episodes.csv", parse_dates=["onset", "end", "peak_month"])
    waves = wave_arrays(df, episodes, 3.0, "blind")
    return ReplayData(df, run.X, run.coords, lift, forces, fxr, episodes, waves)


def eligible_months() -> list[str]:
    """Tháng có thể khóa: từ replay_start đến 12 tháng trước cuối dữ liệu (cần 12 tháng sau để biết kết quả)."""
    cfg = settings()["period"]
    last = pd.Timestamp(cfg["end"] + "-01") - pd.DateOffset(months=HORIZON)
    return [d.strftime("%Y-%m") for d in pd.date_range(cfg["replay_start"] + "-01", last, freq="MS")]


def row_index(rd: ReplayData, country: str, month: str) -> int:
    sel = np.flatnonzero(((rd.df.country == country) & (rd.df.date == pd.Timestamp(month + "-01"))).to_numpy())
    if len(sel) != 1:
        raise KeyError(f"Không có dòng cho {country} {month}")
    return int(sel[0])


def history(rd: ReplayData, i: int, months: int = HISTORY_MONTHS) -> pd.DataFrame:
    """Chuỗi của quốc gia ở dòng i trong `months` tháng đến hết t (không có gì sau t)."""
    t, c = rd.df.at[i, "date"], rd.df.at[i, "country"]
    m = (rd.df.country == c) & (rd.df.date <= t) & (rd.df.date > t - pd.DateOffset(months=months))
    h = rd.df.loc[m, ["date", "emp", "thr_3s", "exceed_3s"]].copy()
    h["emp_ratio"] = h["emp"] / h["thr_3s"]
    h = h.merge(rd.fxr[rd.fxr.country == c][["date", "fx", "reserves"]], on="date", how="left")
    h["fx_idx"] = 100 * h["fx"] / h["fx"].iloc[0]
    h["reserves_idx"] = 100 * h["reserves"] / h["reserves"].iloc[0]
    z = rd.forces_z.loc[m].reset_index(drop=True)
    for ch in CHANNELS:
        h[ch] = z[ch].to_numpy()
    assert h["date"].max() <= t
    return h.reset_index(drop=True)


def map_view(rd: ReplayData, i: int) -> pd.DataFrame:
    """Bản đồ blind ở tháng t: mọi quốc gia–tháng đến hết t; pha chỉ hiện nếu đã biết kết quả (j + 12 <= t)."""
    t = rd.df.at[i, "date"]
    m = (rd.df.date <= t).to_numpy()
    v = rd.coords.loc[m, ["date", "country", "PC1", "PC2"]].copy()
    known = v["date"] <= t - pd.DateOffset(months=HORIZON)
    v["phase_3s"] = np.where(known, rd.df.loc[m, "phase_3s"], "unknown")
    for c in ("lift", "lift_lo", "lift_hi"):
        v[c] = np.nan
    assert v["date"].max() <= t
    return v.reset_index(drop=True)


def current_lift(rd: ReplayData, i: int) -> dict:
    r = rd.lift.loc[i]
    return {"lift": r.lift, "lo": r.lift_lo, "hi": r.lift_hi, "pi": r.pi, "n_cand": r.n_cand}


def analog_table(rd: ReplayData, i: int, n: int = 5) -> pd.DataFrame:
    """n giai đoạn lịch sử gần nhất (không gian gốc) với tháng t, chỉ từ tháng đã biết kết quả.

    Mỗi nước chỉ giữ một giai đoạn gần nhất (kể cả chính nước đang xem, ở thời điểm cách xa hơn 12 tháng) để bảng so
    sánh giữa các nước thay vì lặp lại các tháng liền nhau của cùng một nước.
    """
    a = analogs(rd.X, rd.df, rd.df["y12_3s"].to_numpy(), rd.df["phase_3s"].to_numpy(), i, mode="blind", n=rd.df.shape[0],
                waves=rd.waves)
    a = a.assign(country=rd.df.loc[a["row"], "country"].to_numpy()).drop_duplicates("country").head(n)
    t = rd.df.at[i, "date"]
    out = rd.df.loc[a["row"], ["country", "date", "wave"]].reset_index(drop=True)
    out["distance"] = a["distance"].to_numpy()
    out["outcome"] = np.where(a["y"].to_numpy() > 0, "có", "không")  # khởi phát trong 12 tháng sau
    out["months_ago"] = ((t.year - out["date"].dt.year) * 12 + (t.month - out["date"].dt.month)).astype(int)
    assert (out["date"] + pd.DateOffset(months=HORIZON) <= t).all()  # kết quả của giai đoạn tương tự đã biết ở t
    # giai đoạn đó kết thúc ra sao (US2), chỉ trong HORIZON tháng sau nó, nên đều đã xảy ra trước t
    rows = a["row"].to_numpy()
    nxt = next_onset(rd.df.loc[rows], rd.episodes, 3.0)["onset_idx"].to_numpy()
    out["months_to_onset"] = np.where(nxt >= 0, nxt - rd.df.loc[rows, "month_idx"].to_numpy(), np.nan)
    peaks = []
    for c, d in zip(out["country"], out["date"], strict=True):
        w = rd.df[(rd.df.country == c) & (rd.df.date > d) & (rd.df.date <= d + pd.DateOffset(months=HORIZON))]
        assert w["date"].max() <= t
        peaks.append(float((w["emp"] / w["thr_3s"]).max()))
    out["peak_emp_ratio"] = peaks
    return out


def evidence_note(rd: ReplayData, i: int, names: dict[str, str]) -> str:
    """Ghi chú bằng chứng cho báo cáo cảnh báo (US2), chỉ từ thông tin có đến hết tháng t. Không có nhãn của t."""
    row = rd.df.loc[i]
    t, c = row["date"], row["country"]
    lf = current_lift(rd, i)
    an = analog_table(rd, i)
    lift = ("chưa tính (không đủ láng giềng đã biết kết quả)" if pd.isna(lf["lift"]) else
            f"{lf['lift']:.2f} (khoảng qua k = 10–50: {lf['lo']:.2f}–{lf['hi']:.2f}; tỷ lệ nền π = {lf['pi']:.3f}; 1 = bằng tỷ lệ nền)")
    lines = [f"# Ghi chú bằng chứng: {names[c]} ({c}), tháng {t:%Y-%m}", "",
             f"Chỉ dùng thông tin có đến hết {t:%Y-%m}. Bản đồ và chuẩn hóa fit đến {settings()['period']['calibration_end']} rồi đóng băng.", "",
             "## Vùng lân cận trong quá khứ", f"- Neighborhood Lift: {lift}", "",
             "## Năm giai đoạn lịch sử gần nhất (không gian gốc) và kết cục của chúng", "",
             "| Giai đoạn | Khoảng cách | Khởi phát 3σ trong 12 tháng sau? | Sau bao lâu | EMP cao nhất 12 tháng sau (so ngưỡng 3σ) |",
             "| --- | --- | --- | --- | --- |"]
    for r in an.itertuples():
        after = "" if pd.isna(r.months_to_onset) else f"{int(r.months_to_onset)} tháng"
        lines.append(f"| {names[r.country]} {r.date:%Y-%m} | {r.distance:.2f} | {r.outcome} | {after} | {r.peak_emp_ratio:.2f} |")
    n_yes = int((an["outcome"] == "có").sum())
    lines += ["", f"{n_yes}/{len(an)} giai đoạn tương tự có khởi phát khủng hoảng trong 12 tháng sau.", "",
              "## Giới hạn (ghi vào báo cáo)",
              "- Đây là mô tả vùng lân cận trong quá khứ, không phải xác suất hay dự báo.",
              "- Trên toàn mẫu, Lift của tháng tiền khủng hoảng gần như bằng tháng bình thường (ở không gian kết hợp D, chênh lệch chỉ "
              "+0,01); một Lift cao là dấu hiệu cần xem kỹ, Lift thấp không có nghĩa là an toàn.",
              "- Chỉ có 32 đợt khủng hoảng 3σ trong 12 nước; biến năm công bố trễ 12–18 tháng; không có dữ liệu theo phiên bản công bố."]
    return "\n".join(lines) + "\n"


def reveal(rd: ReplayData, i: int) -> dict:
    """Chỉ gọi SAU khi người xem đã trả lời: nhãn, đợt kế tiếp và chuỗi 24 tháng sau t."""
    row = rd.df.loc[i]
    nxt = next_onset(rd.df.loc[[i]], rd.episodes, 3.0)
    onset_idx = int(nxt["onset_idx"].iloc[0])
    onset = None if onset_idx < 0 else pd.Timestamp(year=onset_idx // 12, month=onset_idx % 12 + 1, day=1)
    t = row["date"]
    m = (rd.df.country == row["country"]) & (rd.df.date >= t) & (rd.df.date <= t + pd.DateOffset(months=24))
    fut = rd.df.loc[m, ["date", "emp", "thr_3s"]].copy()
    fut["emp_ratio"] = fut["emp"] / fut["thr_3s"]
    # tháng đang nằm trong một đợt: nhãn y12 chỉ nói về đợt MỚI, nên nêu đợt mà tháng này thuộc về
    in_onset = None
    if row["phase_3s"] == "crisis":
        e = rd.episodes[(rd.episodes.country == row["country"]) & (rd.episodes.k == 3.0)
                        & (rd.episodes.episode == int(row["episode_id_3s"]))]
        in_onset = None if e.empty else e["onset"].iloc[0]
    return {"y12": float(row["y12_3s"]), "phase": row["phase_3s"], "onset": onset, "future": fut.reset_index(drop=True),
            "wave": row["wave"], "in_episode_onset": in_onset}
