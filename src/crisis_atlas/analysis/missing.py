"""Trạng thái dữ liệu theo quốc gia × biến × năm, cho trang "Dữ liệu & dữ liệu thiếu".

Chỉ ĐỌC dữ liệu đã có (data/raw, data/external) bằng chính các hàm đọc của features/panel.py, nên logic thay thế và độ trễ
công bố khớp đúng với bảng đặc trưng. Không tính lại phân tích.

Bốn trạng thái của một ô (quốc gia, biến, năm):
- "có":                    nguồn chính có giá trị năm đó;
- "thay bằng nguồn khác":  nguồn chính không có, panel dùng nguồn thay thế (nợ ngắn hạn: BIS thay WDI; lạm phát Argentina:
                           chỉ số giảm phát GDP thay CPI, dùng cho MỌI năm của Argentina để chuỗi đồng nhất);
- "chưa công bố":          năm Y có tháng công bố (12/Y + độ trễ) sau tháng cuối của cửa sổ nghiên cứu, nên panel chưa được
                           dùng, dù file tải về có hay không có giá trị;
- "thiếu thật":            không nguồn nào có. Trong panel, ô thiếu ở giữa chuỗi được thay bằng năm gần nhất đã công bố
                           (chỉ điền xuôi, không nội suy ngược).
Biến tháng (tỷ giá, dự trữ, GPR) không có độ trễ công bố: "có" nếu đủ 12 tháng của năm, "thiếu thật" nếu thiếu tháng nào.

Mỗi biến năm chỉ được xét từ năm ĐẦU TIÊN panel thật sự dùng tới (năm Y lớn nhất có 12/Y + độ trễ <= tháng đầu cửa sổ);
các năm sớm hơn không bao giờ vào panel nên không tính là thiếu. Biến tháng xét từ 1994 (cần tháng 12/1994 cho thay đổi
đầu tiên và 12 tháng trước cho thay đổi 12 tháng).
"""

from __future__ import annotations

import pandas as pd

from crisis_atlas.config import settings
from crisis_atlas.features import panel as P

STATUSES = ["có", "thay bằng nguồn khác", "chưa công bố", "thiếu thật"]
MONTHLY_FIRST_YEAR = 1994


def first_used_year(lag_months: int) -> int:
    """Năm Y lớn nhất mà 12/Y + độ trễ <= tháng đầu cửa sổ: năm sớm nhất panel dùng tới."""
    start = pd.Timestamp(settings()["period"]["start"] + "-01")
    y = start.year
    while pd.Timestamp(f"{y}-12-01") + pd.DateOffset(months=lag_months) > start:
        y -= 1
    return y


def _annual_vars() -> list[dict]:
    lag = settings()["anti_leakage"]["annual_publication_lag_months"]
    st_lag = max(lag["wdi"], lag["bis_composite"])
    st = P.st_debt_to_reserves()  # đã có cột src: WDI ưu tiên, BIS khi WDI không có
    infl_primary = P._wdi("inflation")
    infl_used = P.inflation()
    return [
        dict(var="st_ext_debt_to_reserves", label="Nợ NN ngắn hạn / dự trữ", group="B", lag=st_lag,
             primary=st[st.src == "WDI"], substitute=st[st.src == "BIS"]),
        dict(var="net_fuel_imports_signed", label="NK ròng nhiên liệu / GDP", group="B", lag=lag["wdi"],
             primary=P.net_fuel_imports_gdp(), substitute=None),
        dict(var="chinn_ito_kaopen", label="Mở cửa vốn Chinn–Ito", group="B", lag=lag["chinn_ito"],
             primary=P.chinn_ito(), substitute=None),
        dict(var="credit_growth", label="Tăng tín dụng tư nhân / GDP", group="V", lag=lag["wdi"],
             primary=P.credit_growth(), substitute=None),
        dict(var="inflation", label="Lạm phát", group="V", lag=lag["wdi"],
             primary=infl_primary[infl_primary.country != "ARG"], substitute=infl_used[infl_used.country == "ARG"]),
        dict(var="current_account", label="Cán cân vãng lai / GDP", group="V", lag=lag["wdi"],
             primary=P._wdi("current_account"), substitute=None),
        dict(var="reserves_months_imports", label="Dự trữ (tháng nhập khẩu)", group="R", lag=lag["wdi"],
             primary=P._wdi("reserves_months_imports"), substitute=None),
    ]


def _monthly_vars() -> list[dict]:
    emp = settings()["labels"]["emp"]
    return [
        dict(var="fx", label="Tỷ giá nội tệ/USD (tháng)", group="nhãn", raw=emp["fx_series"]),
        dict(var="reserves", label="Dự trữ ngoại hối (tháng)", group="nhãn", raw=emp["reserves_series"]),
    ]


def status_table(countries: list[str] | None = None) -> pd.DataFrame:
    """Dạng dài: country, var, label, group, year, status (từ năm đầu tiên panel dùng tới → năm cuối cửa sổ).

    countries: mặc định 12 nước chính; có thể thêm VNM (minh họa, có khoảng trống thật).
    """
    cfg = settings()
    countries = countries or list(cfg["countries"])
    end = pd.Timestamp(cfg["period"]["end"] + "-01")
    rows = []
    for v in _annual_vars():
        have = set(map(tuple, v["primary"].dropna(subset=["value"])[["country", "year"]].astype({"year": int}).to_numpy()))
        sub = set() if v["substitute"] is None else \
            set(map(tuple, v["substitute"].dropna(subset=["value"])[["country", "year"]].astype({"year": int}).to_numpy()))
        for c in countries:
            for y in range(first_used_year(v["lag"]), end.year + 1):
                published = pd.Timestamp(f"{y}-12-01") + pd.DateOffset(months=v["lag"])
                if published > end:
                    s = "chưa công bố"
                elif (c, y) in have:
                    s = "có"
                elif (c, y) in sub:
                    s = "thay bằng nguồn khác"
                else:
                    s = "thiếu thật"
                rows.append((c, v["var"], v["label"], v["group"], y, s))
    gpr = P.gpr_country(countries)
    monthly = [(m["var"], m["label"], m["group"], P._wide(m["raw"])) for m in _monthly_vars()]
    monthly.append(("gpr_country", "GPR riêng từng nước (tháng)", "G", gpr))
    for var, label, group, wide in monthly:
        for c in countries:
            s_c = wide[c] if c in wide else pd.Series(dtype=float)
            for y in range(MONTHLY_FIRST_YEAR, end.year + 1):
                vals = s_c[(s_c.index.year == y)].dropna()
                rows.append((c, var, label, group, y, "có" if len(vals) >= 12 else "thiếu thật"))
    return pd.DataFrame(rows, columns=["country", "var", "label", "group", "year", "status"])


def summary(st: pd.DataFrame) -> pd.DataFrame:
    """Số ô theo trạng thái cho mỗi (biến, nước)."""
    return st.groupby(["label", "country", "status"]).size().unstack(fill_value=0).reindex(columns=STATUSES, fill_value=0)
