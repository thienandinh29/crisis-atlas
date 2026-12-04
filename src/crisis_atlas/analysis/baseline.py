"""Baseline cho mini user study: dashboard chuỗi thời gian thông thường, cùng dữ liệu với CRISIS ATLAS.

Công bằng giữa hai giao diện (xem plan.md): cùng quốc gia–tháng, cùng cửa sổ 60 tháng đến hết t, cùng quy tắc che tương lai
(không có gì sau t), cùng biến gốc, cùng thời điểm công bố của biến năm. Baseline chỉ vẽ biến gốc dưới dạng đường riêng lẻ;
không có bản đồ, Lift, giai đoạn tương tự, và ngoại lực không được nhân với phơi nhiễm (người xem tự kết hợp).
"""

from __future__ import annotations

import pandas as pd

from .replay import HISTORY_MONTHS, ReplayData, history

# (cột, tiêu đề, kiểu vẽ). Kiểu "step" cho biến năm (giữ nguyên giá trị đến khi có số mới công bố).
PANELS = [
    ("fx_idx", "Tỷ giá nội tệ/USD (đầu cửa sổ = 100)", "line"),
    ("reserves_idx", "Dự trữ ngoại hối (đầu cửa sổ = 100)", "line"),
    ("emp_ratio", "EMP so với ngưỡng 3σ (1 = chạm ngưỡng)", "line"),
    ("fed_funds", "Lãi suất Fed (%)", "line"),
    ("vix", "VIX", "line"),
    ("brent", "Giá dầu Brent (USD/thùng)", "line"),
    ("usd_neer", "Chỉ số USD danh nghĩa rộng (BIS)", "line"),
    ("gpr_country", "Rủi ro địa chính trị của nước (GPR)", "line"),
    ("st_ext_debt_to_reserves", "Nợ ngoại ngắn hạn / dự trữ (%)", "step"),
    ("chinn_ito_kaopen", "Mở cửa tài khoản vốn (Chinn–Ito)", "step"),
    ("net_fuel_pct", "Nhập khẩu ròng nhiên liệu / GDP (%)", "step"),
    ("credit_growth", "Thay đổi tín dụng tư nhân / GDP (điểm %)", "step"),
    ("inflation", "Lạm phát (%)", "step"),
    ("current_account", "Cán cân vãng lai / GDP (%)", "step"),
    ("reserves_months_imports", "Dự trữ (tháng nhập khẩu)", "step"),
]

RAW_COLUMNS = ["fed_funds", "vix", "brent", "usd_neer", "gpr_country", "st_ext_debt_to_reserves", "chinn_ito_kaopen",
               "net_fuel_imports_signed", "credit_growth", "inflation", "current_account", "reserves_months_imports"]


def baseline_view(rd: ReplayData, i: int, months: int = HISTORY_MONTHS) -> pd.DataFrame:
    """Các chuỗi baseline của quốc gia ở dòng i, `months` tháng đến hết t (không có gì sau t)."""
    h = history(rd, i, months)  # tỷ giá, dự trữ, EMP/ngưỡng: đúng hàm mà ATLAS dùng
    t, c = rd.df.at[i, "date"], rd.df.at[i, "country"]
    raw = rd.df.loc[(rd.df.country == c) & (rd.df.date <= t), ["date", *RAW_COLUMNS]]
    out = h[["date", "fx_idx", "reserves_idx", "emp_ratio", "exceed_3s"]].merge(raw, on="date", how="left", validate="one_to_one")
    out["net_fuel_pct"] = 100 * out["net_fuel_imports_signed"]
    assert out["date"].max() <= t and len(out) == len(h)
    return out
