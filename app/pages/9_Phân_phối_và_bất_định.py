"""Phân phối & bất định: phân phối EMP của 12 nước, phân phối Lift ở tháng tiền khủng hoảng so với bình thường."""

import pandas as pd
import streamlit as st

from crisis_atlas.config import PROCESSED_DIR, ROOT, settings
from crisis_atlas.viz import data, ui
from crisis_atlas.viz.dist_fig import (
    emp_small_multiples,
    forest_fig,
    forest_rows,
    lift_box,
)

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

# ---------------------------------------------------------------- 3. bất định: forest plot
st.divider()
boot = pd.read_csv(ROOT / "reports" / "ablation_bootstrap.csv")
main_rule, sens_rule = CFG["lift"]["wave_rule"], CFG["lift"]["wave_rule_sensitivity"]
c1, c2 = st.columns(2)
rule = c1.radio("Quy tắc loại láng giềng", [main_rule, sens_rule], horizontal=True, key="dist_rule",
                format_func={main_rule: "đợt khởi phát kế tiếp (chính)", sens_rule: "theo lịch (độ nhạy)"}.get)
label = c2.radio("Ngưỡng nhãn", ["3s", "2s"], horizontal=True, key="dist_label", format_func={"3s": "3σ (chính)", "2s": "2σ (độ nhạy)"}.get)
fr = forest_rows(boot, rule, label)
sure = fr[fr.status == "không chứa 0"]
edge = fr[fr.status == "sát 0"]
if len(sure):
    where = ", ".join(sorted(set(sure["mode"])))
    what = " và ".join(sorted(set(sure.pair)))
    lead = f"Chỉ {len(sure)}/{len(fr)} khoảng tin cậy không chứa 0 một cách rõ ràng, đều ở chế độ {where} ({what})"
    if len(edge):
        lead += f"; thêm {len(edge)} khoảng chỉ vừa lọt khỏi 0 (cận {edge.ci_lo.abs().min():.3f})"
elif len(edge):
    lead = f"Không khoảng nào không chứa 0 một cách rõ ràng; {len(edge)}/{len(fr)} khoảng chỉ vừa lọt khỏi 0"
else:
    lead = f"Cả {len(fr)} khoảng tin cậy đều chứa 0"
blind_all = (fr[fr["mode"] == "blind"].status != "chứa 0").any()
st.subheader("3 · " + lead + ("" if blind_all else "; ở chế độ blind mọi khoảng đều chứa 0"))
st.plotly_chart(forest_fig(fr), key=f"dist_forest_{rule}_{label}", width="stretch")
st.caption(
    "Mỗi dòng là hiệu giữa hai không gian của chỉ số Lift tháng tiền khủng hoảng − Lift tháng bình thường (ví dụ C − B > 0: không gian "
    "ngoại lực hiệu dụng tách tiền khủng hoảng tốt hơn không gian nội tại). Điểm = ước lượng; thanh = khoảng 95% bootstrap ghép đôi "
    "theo cụm (2.000 lần lấy mẫu). **Khoảng chứa 0 = chưa thấy khác biệt đáng tin** (vạch đỏ sẫm ở 0); hình thoi rỗng là khoảng có cận cách 0 chưa tới 0,01, kết luận chưa vững với số lần lấy mẫu này. \"Cụm theo đợt\" coi các nước cùng "
    "làn sóng là độc lập nên khoảng hẹp hơn (lạc quan); \"cụm theo làn sóng\" thận trọng hơn nhưng có ít cụm. Số liệu mô tả trong mẫu, "
    "không phải dự báo. Nguồn: reports/ablation_bootstrap.csv.")
ui.sidebar_controls()
