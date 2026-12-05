"""Phân phối & bất định: phân phối EMP của 12 nước, phân phối Lift ở tháng tiền khủng hoảng so với bình thường."""

import pandas as pd
import streamlit as st

from crisis_atlas.config import PROCESSED_DIR, ROOT, settings
from crisis_atlas.viz import data, ui
from crisis_atlas.viz.dist_fig import emp_small_multiples, lift_box

st.set_page_config(page_title="Phân phối & bất định", layout="wide")

CORE = data.core_countries()
NAMES = data.country_names()
CFG = settings()


@st.cache_data
def _emp():
    lab = pd.read_csv(PROCESSED_DIR / "labels.csv", parse_dates=["date"])
    params = pd.read_csv(ROOT / "reports" / "emp_params.csv")
    eps = pd.read_csv(ROOT / "reports" / "emp_episodes.csv", parse_dates=["onset"])
    n3 = eps[(eps.k == 3.0) & (~eps.pre_window)].groupby("country").size()
    return lab[lab.country.isin(CORE)], params[params.country.isin(CORE)], n3


@st.cache_data
def _lift_rows():
    path = PROCESSED_DIR / "lift_rows.csv"
    return pd.read_csv(path, parse_dates=["date"]) if path.exists() else None


st.header("Phân phối & bất định")
st.caption("Phân phối cho thấy hình dạng của dữ liệu (lệch, đuôi dày, chồng lấn) mà một con số trung bình che mất.")

# ---------------------------------------------------------------- 1. phân phối EMP
lab, params, n3 = _emp()
p3 = params[params.k == 3.0].set_index("country")
hi_c, lo_c = p3.threshold.idxmax(), p3.threshold.idxmin()
st.subheader(f"1 · Ngưỡng 3σ của {NAMES[hi_c]} ({p3.at[hi_c, 'threshold']:.2f}) gấp "
             f"{p3.at[hi_c, 'threshold'] / p3.at[lo_c, 'threshold']:.0f} lần {NAMES[lo_c]} ({p3.at[lo_c, 'threshold']:.2f}): "
             "mỗi nước được đo bằng thước của chính mình")
st.plotly_chart(emp_small_multiples(lab, params, n3, NAMES, CORE, CFG["period"]["calibration_end"]), key="dist_emp",
                width="stretch")
st.caption(
    "Chỉ số áp lực ngoại hối EMP theo tháng, 1995–2024 (không thứ nguyên: % mất giá trừ % thay đổi dự trữ có trọng số). Cùng trục "
    "cho 12 nước; giá trị ngoài phân vị 0,5–99,5 được dồn vào cột ở mép. Cột tối = tháng 1995–2005, giai đoạn dùng để tính "
    "trung bình và σ; cột sáng = 2006–2024. **Vì sao số đợt khác nhau:** σ tính riêng từng nước trên giai đoạn hiệu chỉnh, nên nước "
    "ít biến động khi đó (Ấn Độ, Chile) có ngưỡng thấp và nhiều đợt biên độ nhỏ, còn nước có cú sốc lớn ngay trong giai đoạn "
    "hiệu chỉnh (Indonesia 1997–98) có ngưỡng cao và ít đợt. Nguồn: data/processed/labels.csv, reports/emp_params.csv.")

# ---------------------------------------------------------------- 2. phân phối Lift
rows = _lift_rows()
st.divider()
if rows is None:
    st.warning("Chưa có data/processed/lift_rows.csv. Chạy: uv run python scripts/build_analysis.py")
else:
    mode = st.radio("Chế độ", ["historical", "blind"], horizontal=True, key="dist_mode",
                    format_func={"historical": "Historical (toàn lịch sử)", "blind": "Blind (chỉ láng giềng đã biết kết quả, từ 2006)"}.get)
    d = rows[rows["mode"] == mode]
    gap = d.groupby(["space", "phase"]).lift.mean().unstack()
    gap = (gap["pre"] - gap["normal"]).reindex(["B", "C", "D"])
    st.subheader("2 · Lift ở tháng tiền khủng hoảng gần như trùng tháng bình thường (chênh trung bình "
                 + ", ".join(f"{s} {v:+.2f}" for s, v in gap.items()) + "); hai phân phối chồng lấn gần hết")
    st.plotly_chart(lift_box(rows, mode), key=f"dist_lift_{mode}", width="stretch")
    st.caption(
        "Mỗi điểm là một quốc gia–tháng; hộp = tứ phân vị, vạch giữa = trung vị, nét đứt = trung bình. Lift = tỷ lệ tiền khủng hoảng "
        "trong vùng lân cận chia cho tỷ lệ nền (1 = bằng nền), tính trên không gian gốc, trung bình qua k = 10, 20, 30, 50, quy tắc "
        "loại láng giềng chính, nhãn 3σ. Chênh trung bình theo không gian: "
        + ", ".join(f"{s} {v:+.2f}" for s, v in gap.items())
        + " (trùng với reports/ablation.md). B = nội tại, C = ngoại lực hiệu dụng, D = C + B. Số liệu mô tả trong mẫu, không phải "
        "dự báo. Nguồn: data/processed/lift_rows.csv (cùng lần chạy ablation).")
ui.sidebar_controls()
