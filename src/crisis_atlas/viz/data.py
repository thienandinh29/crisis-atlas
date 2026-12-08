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
    "risk_aversion": "VIX × mức mở cửa vốn Chinn–Ito (0 = đóng, 1 = mở)",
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


def state_space_as_of(ss: pd.DataFrame, now: pd.Timestamp) -> pd.DataFrame:
    """Module 3 ở chế độ Blind Replay, đứng ở tháng `now`: bỏ mọi tháng sau `now`, và pha của các tháng chưa biết kết quả
    (trong `pre_crisis_horizon_months` tháng gần nhất, kể cả chính `now`) thành "unknown", như bản đồ của Blind Replay."""
    horizon = settings()["labels"]["pre_crisis_horizon_months"]
    out = ss[ss["date"] <= now].copy()
    out.loc[out["date"] > now - pd.DateOffset(months=horizon), "phase_3s"] = "unknown"
    return out


def calibration_end() -> pd.Timestamp:
    return pd.Timestamp(settings()["period"]["calibration_end"] + "-01")


def replay_start() -> pd.Timestamp:
    return pd.Timestamp(settings()["period"]["replay_start"] + "-01")


def spectrum_as_of(spec: pd.DataFrame, now: pd.Timestamp) -> pd.DataFrame:
    """Module 1 ở chế độ Blind Replay: z chuẩn hóa bằng trung bình và độ lệch chuẩn đến calibration_end rồi đóng băng,
    và bỏ mọi tháng sau `now` (người xem đứng ở tháng `now`, không thấy tương lai)."""
    out = spec[spec["date"] <= now].copy()
    calib = spec["date"] <= calibration_end()
    for c in [c for c in spec.columns if c.startswith("raw_")]:
        ref = spec.loc[calib, c]
        out["z_" + c[4:]] = (out[c] - ref.mean()) / ref.std()
    return out


def load_episodes(k: float = 3.0) -> pd.DataFrame:
    """Các đợt có khởi phát trong cửa sổ nghiên cứu, 12 nước chính."""
    e = pd.read_csv(ROOT / "reports" / "emp_episodes.csv", parse_dates=["onset", "end", "peak_month"])
    return e[(e.k == k) & (~e.pre_window) & e.country.isin(core_countries())].reset_index(drop=True)


def emp_ratio_matrix() -> pd.DataFrame:
    """EMP / ngưỡng 3σ theo nước × tháng (1 = chạm ngưỡng); đọc thẳng từ labels.csv, không tính lại nhãn."""
    lab = pd.read_csv(PROCESSED_DIR / "labels.csv", parse_dates=["date"])
    lab = lab[lab.country.isin(core_countries())]
    return lab.assign(ratio=lab.emp / lab.thr_3s).pivot(index="country", columns="date", values="ratio").reindex(core_countries())


def onset_counts(episodes: pd.DataFrame, months: pd.DatetimeIndex) -> pd.Series:
    return episodes.groupby("onset").size().reindex(months, fill_value=0)


def exposure_matrix(panel: pd.DataFrame, channel: str, *, as_of: pd.Timestamp | None = None,
                    frozen: bool = False) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Ngoại lực hiệu dụng của một kênh: (z-score, giá trị thô, phơi nhiễm) dạng nước × tháng.

    z-score dùng chung một thang cho mọi nước. Nếu có as_of, chỉ dùng các tháng đến hết mốc đó.
    frozen=True (chế độ Blind Replay): trung bình và độ lệch chuẩn lấy từ các tháng đến calibration_end rồi đóng băng.
    """
    col = f"E_{channel}"
    if frozen:
        ref = panel[panel["date"] <= calibration_end()][col]
        mu, sd = ref.mean(), ref.std()
    if as_of is not None:
        panel = panel[panel["date"] <= as_of]
    raw = panel.pivot(index="country", columns="date", values=col).reindex(core_countries())
    if not frozen:
        mu, sd = raw.stack().mean(), raw.stack().std()
    z = (raw - mu) / sd
    exp_col = settings()["transmission_channels"][channel]["exposure"]
    expo = (panel.pivot(index="country", columns="date", values=exp_col).reindex(core_countries())
            if exp_col else pd.DataFrame(1.0, index=raw.index, columns=raw.columns))
    return z, raw, expo


def vulnerability_table(zs: dict[str, pd.DataFrame], month: pd.Timestamp, names: dict[str, str],
                        window: int | None = None, top: int | None = None) -> pd.DataFrame:
    """Bảng theo dõi của US1 tại tháng `month`, chỉ dùng các tháng đến hết `month`.

    Mỗi ô = áp lực dương trung bình (phần dương của z) trong `window` tháng gần nhất của kênh đó, cùng cách tính với bảng
    "3 nước đầu" của Module 2 (ngoại lực là thay đổi theo tháng nên một tháng lẻ rất nhiễu). Xếp theo số kênh mà nước nằm
    trong `top` nước đầu, rồi theo thứ hạng trung bình qua các kênh. Không so z giữa các kênh với nhau vì mỗi kênh một thang.
    Chỉ mô tả áp lực đang có, không phải xác suất khủng hoảng. window, top: config `us1_watch`."""
    cfg = settings()["us1_watch"]
    window, top = window or cfg["window_months"], top or cfg["top"]
    lo = month - pd.DateOffset(months=window - 1)
    sc = pd.DataFrame({CHANNEL_LABELS[ch]: z.loc[:, (z.columns >= lo) & (z.columns <= month)].clip(lower=0).mean(axis=1)
                       for ch, z in zs.items()})
    ranks = sc.rank(ascending=False, method="min")
    n_top = f"Số kênh trong top {top}"
    out = sc.round(2).assign(**{n_top: (ranks <= top).sum(axis=1), "Thứ hạng TB": ranks.mean(axis=1).round(1),
                                f"Các kênh trong top {top}": [", ".join(c for c in sc.columns if ranks.at[i, c] <= top) or "—"
                                                              for i in sc.index]})
    out = out.sort_values([n_top, "Thứ hạng TB"], ascending=[False, True])
    return out.rename(index=lambda c: f"{names[c]} ({c})").rename_axis("Nước").reset_index()


def month_options() -> list[str]:
    cfg = settings()["period"]
    return [d.strftime("%Y-%m") for d in pd.date_range(cfg["start"] + "-01", cfg["end"] + "-01", freq="MS")]


# ---------------------------------------------------------------- module 3: bản đồ trạng thái

FEATURE_LABELS = {
    "E_fed_rate": "Fed × nợ NH", "E_usd_strength": "USD × nợ NH", "E_risk_aversion": "VIX × mở vốn",
    "E_oil": "Dầu × NK nhiên liệu", "E_geopolitics": "GPR nước",
    "credit_growth": "Tăng tín dụng", "inflation": "Lạm phát", "current_account": "Vãng lai/GDP",
    "reserves_months_imports": "Dự trữ (tháng NK)", "reserves_chg_12m_lag1": "Δ dự trữ 12 tháng",
    "fx_chg_12m_lag1": "Δ tỷ giá 12 tháng",
}


def load_state_space(mode: str, per_country: bool = False) -> pd.DataFrame:
    """Tọa độ PCA (+ pha, Lift) của chế độ 'historical' hoặc 'blind' (hoặc bản chuẩn hóa theo từng nước, chỉ historical)."""
    name = "state_space_historical_percountry" if per_country else f"state_space_{mode}"
    ss = pd.read_csv(PROCESSED_DIR / f"{name}.csv", parse_dates=["date"])
    for c in ("lift", "lift_lo", "lift_hi"):  # bản chuẩn hóa theo từng nước không tính Lift
        if c not in ss:
            ss[c] = float("nan")
    return ss.sort_values(["country", "date"]).reset_index(drop=True)


def load_loadings(mode: str, per_country: bool = False) -> pd.DataFrame:
    name = "pca_loadings_historical_percountry" if per_country else f"pca_loadings_{mode}"
    ld = pd.read_csv(ROOT / "reports" / f"{name}.csv", index_col=0, encoding="utf-8-sig")
    return ld


def load_pca_meta() -> dict:
    import json

    return json.loads((PROCESSED_DIR / "pca_meta.json").read_text(encoding="utf-8"))
