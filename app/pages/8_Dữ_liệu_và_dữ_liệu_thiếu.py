"""Dữ liệu & dữ liệu thiếu: phân loại biến, quy trình từ dữ liệu thô đến dashboard, độ phủ và cách xử lý dữ liệu thiếu."""

import pandas as pd
import streamlit as st

from crisis_atlas.analysis.missing import STATUSES, status_table
from crisis_atlas.config import ROOT, settings
from crisis_atlas.viz import catalog, data, ui
from crisis_atlas.viz.missing_fig import coverage_fig, coverage_matrix, status_fig

st.set_page_config(page_title="Dữ liệu & dữ liệu thiếu", layout="wide")

CORE = data.core_countries()
NAMES = {**data.country_names(), "VNM": "Việt Nam (minh họa)"}
lag = settings()["anti_leakage"]["annual_publication_lag_months"]


@st.cache_data
def _coverage():
    return pd.read_csv(ROOT / "reports" / "coverage_long.csv")


@st.cache_data
def _status(country: str):
    return status_table([country])


st.header("Dữ liệu & dữ liệu thiếu")
st.caption("12 nền kinh tế × 360 tháng (1995-01 → 2024-12). Trang này cho biết mỗi biến thuộc kiểu dữ liệu nào, dữ liệu đi qua "
           "những bước nào để thành dashboard, và chỗ nào thiếu, thiếu vì sao, đã xử lý ra sao.")

# ---------------------------------------------------------------- 1. phân loại biến
st.subheader("1 · Phân loại biến: phần lớn là tỉ lệ và khoảng theo tháng; quốc gia vừa là định danh vừa là không gian")
st.table(pd.DataFrame(catalog.VARIABLES, columns=catalog.COLUMNS).set_index("Biến"))  # xuống dòng, không cắt chữ
st.caption("Nhóm: G = áp lực toàn cầu, B = mức phơi nhiễm, V = dễ tổn thương, R = chống chịu, E = ngoại lực hiệu dụng, "
           "nhãn = dùng để xác định khủng hoảng. Kiểu dữ liệu theo thang đo: định danh, thứ tự, khoảng, tỉ lệ; cộng thời gian "
           "và không gian. Nguồn chi tiết: config/sources.yaml.")

# ---------------------------------------------------------------- 2. quy trình
st.subheader("2 · Quy trình: dữ liệu năm phải chờ tới tháng công bố mới được dùng, rồi mới thành nhãn, không gian trạng thái và Lift")
st.graphviz_chart(catalog.pipeline_dot(), width="content")
st.caption(f"Độ trễ công bố: WDI {lag['wdi']} tháng, chuỗi ghép BIS {lag['bis_composite']} tháng, Chinn–Ito {lag['chinn_ito']} tháng "
           "(config/settings.yaml). Mọi bước chạy lại được bằng scripts/ trong repo.")

# ---------------------------------------------------------------- 3. độ phủ (coverage_long.csv)
cov = _coverage()
m = coverage_matrix(cov, CORE)
low = cov[cov.country.isin(CORE) & (cov.pct < 90) & cov.variable.isin(["wdi_st_debt_to_reserves", "wdi_inflation"])]
final_ok = cov[cov.country.isin(CORE) & cov.variable.isin(["st_debt_final", "inflation_final"])].pct.min() >= 99.95
who = lambda v: ", ".join(NAMES[c] for c in low[low.variable == v].country)
title = ("3 · Nguồn chính chỉ thiếu ở nợ ngắn hạn WDI (" + who("wdi_st_debt_to_reserves") + ") và lạm phát CPI ("
         + who("wdi_inflation") + ")" + ("; sau khi thay nguồn, mọi chuỗi panel dùng đều đủ 100%" if final_ok else ""))
st.subheader(title)
st.plotly_chart(coverage_fig(m, NAMES), key="miss_cov", width="stretch")
st.caption("% số kỳ (tháng, quý hoặc năm) có dữ liệu trong 1995–2024, theo từng nước; ô đủ 100% để gần trắng, ô thiếu ghi số. "
           "Chuỗi BIS 92%: trước năm 2000 BIS chỉ công bố nửa năm (tháng 6, 12); panel chỉ dùng quý 4 nên không thiếu. "
           "Chinn–Ito 97%: bản mới nhất dừng ở 2023. Nguồn: reports/coverage_long.csv (scripts/check_coverage.py).")

# ---------------------------------------------------------------- 4. trạng thái theo năm (data/raw)
opts = [*CORE, "VNM"]
default = ui.get_country() if ui.get_country() in opts else CORE[0]
country = st.selectbox("Nước", opts, index=opts.index(default), format_func=NAMES.get, key="miss_country",
                       help="Việt Nam chỉ là trường hợp minh họa (không nằm trong phân tích), có khoảng trống thật trong dữ liệu.")
stt = _status(country)
counts = stt.status.value_counts().reindex(STATUSES, fill_value=0)
if counts["thiếu thật"]:
    yrs = stt[stt.status == "thiếu thật"].year
    finding = f"{counts['thiếu thật']} ô thiếu thật, chủ yếu {yrs.quantile(0.1):.0f}–{yrs.quantile(0.9):.0f}"
else:
    finding = "không ô nào thiếu thật"
st.subheader(f"4 · {NAMES[country]}: {finding}; {counts['chưa công bố']} ô chưa công bố ở cuối cửa sổ"
             + (f", {counts['thay bằng nguồn khác']} ô dùng nguồn thay thế" if counts["thay bằng nguồn khác"] else ""))
st.plotly_chart(status_fig(stt), key=f"miss_status_{country}", width="stretch")
st.caption("Mỗi ô là một biến × một năm, chỉ tính từ năm đầu tiên panel dùng tới. Thiếu thật = không nguồn nào có. "
           "Chưa công bố = năm Y có tháng công bố (12/Y + độ trễ) sau 12/2024. Biến tháng: đủ 12 tháng mới tính là có. "
           "Nguồn: data/raw và data/external (World Bank WDI, BIS, IMF, Caldara–Iacoviello, Chinn–Ito).")
ui.sidebar_controls()

# ---------------------------------------------------------------- 5. cách xử lý
st.subheader("5 · Cách xử lý dữ liệu thiếu")
st.markdown(
    "- **Không nội suy ngược.** Biến năm Y chỉ xuất hiện từ tháng 12/Y + độ trễ công bố; trước đó panel dùng năm gần nhất "
    "**đã** công bố (chỉ điền xuôi). Nhờ vậy không tháng nào dùng số liệu chưa có ở thời điểm đó.\n"
    "- **Thay nguồn có ghi lại.** Nợ ngắn hạn: WDI nếu có, không thì yêu cầu ≤ 1 năm của ngân hàng báo cáo BIS chia dự trữ IMF "
    "(cột `st_debt_src` trong panel ghi nguồn từng tháng). Lạm phát Argentina: chỉ số giảm phát GDP cho mọi năm, để chuỗi đồng nhất.\n"
    "- **Chưa công bố ≠ thiếu.** Năm cuối của các biến năm chưa tới tháng công bố trong cửa sổ, nên panel giữ năm trước đó.\n"
    "- **Kết quả:** 12 nước chính không còn ô trống nào trong panel (có test kiểm). Việt Nam chỉ là trường hợp minh họa theo "
    "đề xuất (dùng khi thiếu dự trữ theo tháng); dữ liệu của nó có khoảng trống thật ở đầu giai đoạn, kể cả dự trữ theo tháng.")
