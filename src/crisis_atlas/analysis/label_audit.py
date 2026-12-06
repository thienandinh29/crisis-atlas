"""Chẩn đoán nhãn EMP bằng cách đặt cạnh khủng hoảng tiền tệ của Laeven & Valencia 2018.

Chỉ đọc dữ liệu đã dựng; không đổi nhãn, ngưỡng hay kết quả nào. Mọi đại lượng đều tính lại được từ data/processed:

- ratio = EMP / ngưỡng 3σ của nước (1 = chạm ngưỡng 3σ); r2 = ngưỡng 2σ / ngưỡng 3σ.
- fx_part, res_part: tách EMP = Δe/e − (σe/σr)·Δr/r thành phần do tỷ giá (Δe/e) và phần do dự trữ (EMP − Δe/e), cũng chia cho ngưỡng 3σ,
  nên fx_part + res_part = ratio (đã kiểm: khớp EMP trong labels.csv tới sai số làm tròn).
- rise12 = % tăng của tỷ giá nội tệ/USD so với 12 tháng trước (tăng = nội tệ mất giá). L&V gọi là khủng hoảng tiền tệ khi mất giá từ 30% trong năm;
  L&V tính theo năm và không công bố đúng công thức trong file, nên mốc 30% chỉ là mốc tham khảo.
"""

from __future__ import annotations

import pandas as pd

KINDS = ["cả hai", "chỉ L&V", "chỉ EMP"]


def audit_panel(labels: pd.DataFrame, fx: pd.DataFrame) -> pd.DataFrame:
    """Mỗi nước × tháng: ratio, r2, fx_part, res_part, rise12."""
    d = labels.merge(fx[["date", "country", "fx"]], on=["date", "country"], how="left").sort_values(["country", "date"])
    de = d.groupby("country").fx.pct_change(fill_method=None)
    d["ratio"] = d.emp / d.thr_3s
    d["r2"] = d.thr_2s / d.thr_3s
    d["fx_part"] = de / d.thr_3s
    d["res_part"] = (d.emp - de) / d.thr_3s
    d["rise12"] = d.groupby("country").fx.transform(lambda s: s / s.shift(12) - 1) * 100
    return d[["date", "country", "emp", "thr_3s", "ratio", "r2", "fx_part", "res_part", "rise12"]].reset_index(drop=True)


def _window(panel: pd.DataFrame, country: str, start, end) -> pd.DataFrame:
    return panel[(panel.country == country) & (panel.date >= start) & (panel.date <= end)]


def audit_events(panel: pd.DataFrame, lv: pd.DataFrame, lv_emp: pd.DataFrame, tol_years: int) -> pd.DataFrame:
    """Mỗi khủng hoảng L&V (và mỗi đợt EMP 3σ không có L&V gần) một dòng: loại, mức tăng tỷ giá 12 tháng lớn nhất và EMP/ngưỡng lớn nhất trong cửa sổ.

    lv: reports/laeven_valencia_currency_check.csv (country, lv_start, emp3_near); lv_emp: …_emp.csv (country, onset_month, lv_start_near).
    Cửa sổ giống quy tắc ghép: [năm L&V − tol, năm L&V + tol] cho khủng hoảng L&V, ±tol năm quanh tháng khởi phát cho đợt EMP.
    Một đợt EMP đã có L&V gần được đại diện bởi chính khủng hoảng L&V đó (loại "cả hai"), để không vẽ hai lần.
    """
    rows = []
    for r in lv.itertuples():
        y = int(r.lv_start)
        w = _window(panel, r.country, pd.Timestamp(f"{y - tol_years}-01-01"), pd.Timestamp(f"{y + tol_years}-12-01"))
        rows.append({"kind": "cả hai" if str(r.emp3_near) else "chỉ L&V", "country": r.country, "label": f"{r.country} {y}",
                     "when": f"{y}", "rise12_max": w.rise12.max(), "ratio_max": w.ratio.max(), "emp3_near": str(r.emp3_near)})
    for r in lv_emp[lv_emp.lv_start_near.astype(str) == ""].itertuples():
        t = pd.Timestamp(r.onset_month + "-01")
        w = _window(panel, r.country, t - pd.DateOffset(years=tol_years), t + pd.DateOffset(years=tol_years))
        rows.append({"kind": "chỉ EMP", "country": r.country, "label": f"{r.country} {r.onset_month}", "when": r.onset_month,
                     "rise12_max": w.rise12.max(), "ratio_max": w.ratio.max(), "emp3_near": r.onset_month})
    return pd.DataFrame(rows, columns=["kind", "country", "label", "when", "rise12_max", "ratio_max", "emp3_near"])


def reserve_driven(panel: pd.DataFrame, onsets: pd.DataFrame) -> pd.DataFrame:
    """Đợt khởi phát 3σ mà phần do dự trữ lớn hơn phần do tỷ giá ở chính tháng khởi phát (onsets: country, onset_month)."""
    rows = []
    for r in onsets.itertuples():
        x = panel[(panel.country == r.country) & (panel.date == pd.Timestamp(r.onset_month + "-01"))]
        if len(x) and x.res_part.iloc[0] > x.fx_part.iloc[0]:
            rows.append({"country": r.country, "onset_month": r.onset_month, "fx_part": float(x.fx_part.iloc[0]),
                         "res_part": float(x.res_part.iloc[0]), "rise12": float(x.rise12.iloc[0])})
    return pd.DataFrame(rows, columns=["country", "onset_month", "fx_part", "res_part", "rise12"])


def reserve_moves(raw: pd.DataFrame) -> pd.DataFrame:
    """% thay đổi dự trữ theo tháng từ chuỗi thô của IMF (data/raw/imf_reserves_usd.csv: date, country, value)."""
    d = raw.sort_values(["country", "date"]).copy()
    d["pct"] = d.groupby("country").value.pct_change(fill_method=None) * 100
    return d[["date", "country", "value", "pct"]].reset_index(drop=True)


def jump_counts(moves: pd.DataFrame, country: str, jump_pct: float, periods: list[tuple[str, str]]) -> pd.DataFrame:
    """Số tháng dự trữ thay đổi từ jump_pct% trở lên (cả tăng và giảm) và độ lệch chuẩn % thay đổi, theo từng giai đoạn."""
    rows = []
    for a, b in periods:
        x = moves[(moves.country == country) & (moves.date >= a) & (moves.date <= b)].pct.dropna()
        rows.append({"period": f"{a[:4]}–{b[:4]}", "months": len(x), "jumps": int((x.abs() >= jump_pct).sum()), "sd": float(x.std())})
    return pd.DataFrame(rows, columns=["period", "months", "jumps", "sd"])
