"""Baseline · dashboard chuỗi thời gian (giao diện B của mini user study): cùng dữ liệu, cùng quy tắc che tương lai, chỉ khác cách trình bày."""

import pandas as pd
import streamlit as st

from crisis_atlas.analysis import replay as rp
from crisis_atlas.analysis.baseline import PANELS, baseline_view
from crisis_atlas.viz import data, plain, ui, us1_ui
from crisis_atlas.viz import replay_ui as rui
from crisis_atlas.viz.baseline import baseline_fig

st.set_page_config(page_title="Baseline chuỗi thời gian", layout="wide")


@st.cache_resource
def _rd():
    return rp.load_replay_data()


rd = _rd()
st.header("Baseline · dashboard chuỗi thời gian")
st.caption("Giao diện đối chứng của mini user study: các biến gốc vẽ thành đường riêng lẻ trong 60 tháng đến hết tháng đã khóa. "
           "Cùng dữ liệu, cùng quy tắc che tương lai (không có gì sau tháng khóa), cùng câu hỏi và cách trả lời như Blind Replay; "
           "không có bản đồ, Lift hay giai đoạn tương tự. Biến năm hiện từ tháng được công bố (trễ 12–18 tháng). "
           "Hãy tự phán đoán trước khi mở kết quả.")
with st.expander("Các chỉ số nghĩa là gì? (giải thích bằng lời thường)"):
    st.table(pd.DataFrame(plain.guide_rows([p[0] for p in PANELS] + ["forces"])).set_index("Chỉ số"))
    st.caption("Nhãn \"↑ xấu\" / \"↓ xấu\" trên tiêu đề mỗi biểu đồ cho biết chiều nào là đáng lo. Thêm sau mini user study, theo góp ý của người tham gia.")

if us1_ui.task_type_selector() == "US1":  # nhiệm vụ US1: cùng câu hỏi và cách trả lời ở cả hai giao diện
    us1_ui.us1_task("baseline", data.load_panel(), data.load_episodes(3.0))
    rui.session_log(True)
    st.stop()  # nhiệm vụ nghiên cứu: không hiện điều khiển ở thanh bên (nước, khoảng thời gian) để khỏi nhầm với ca đang làm

case = rui.select_case(rd, "baseline")
if case is None:
    st.stop()
i = rp.row_index(rd, case.country, case.month)

st.plotly_chart(baseline_fig(baseline_view(rd, i), case.study), key=f"bl_{case.key}", width="stretch")
st.caption("Đường nét đứt đỏ là ngưỡng 3σ của EMP; chấm đỏ là tháng EMP vượt ngưỡng. Biến năm vẽ dạng bậc thang.")

rui.answer_and_reveal(rd, case, i)
rui.session_log(case.study)
if not case.study:  # chế độ nghiên cứu: ẩn điều khiển thanh bên, tránh người tham gia nhầm nước ở thanh bên với nước của ca
    ui.sidebar_controls()
