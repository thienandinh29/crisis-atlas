"""Module 5 · Blind Replay: nếu đứng ở quá khứ, ta có nhận ra không? (giao diện A của mini user study)"""

import pandas as pd
import streamlit as st

from crisis_atlas.analysis import replay as rp
from crisis_atlas.viz import data, plain, ui, us1_ui
from crisis_atlas.viz import map as vmap
from crisis_atlas.viz import replay as vr
from crisis_atlas.viz import replay_ui as rui

st.set_page_config(page_title="Blind Replay", layout="wide")


@st.cache_resource
def _rd():
    return rp.load_replay_data()


rd = _rd()
st.header("5 · Blind Replay")
st.caption("Nếu đứng ở quá khứ, ta có nhận ra không? Bạn đứng ở một tháng đã khóa và chỉ thấy dữ liệu có đến hết tháng đó "
           "(bản đồ dùng PCA fit đến hết 2005 rồi đóng băng). Hãy tự phán đoán trước khi mở kết quả. "
           "Đây là **pseudo-real-time**: không có dữ liệu theo từng phiên bản công bố, nên chỉ che tương lai chứ không tái hiện đúng số liệu lúc đó.")
with st.expander("Các chỉ số nghĩa là gì? (giải thích bằng lời thường)"):
    st.table(pd.DataFrame(plain.guide_rows(["fx_idx", "reserves_idx", "emp_ratio", "forces", "lift"])).set_index("Chỉ số"))
    st.caption("Nhãn \"↑ xấu\" / \"↓ xấu\" trên tiêu đề mỗi biểu đồ cho biết chiều nào là đáng lo. Thêm sau mini user study, theo góp ý của người tham gia.")

if us1_ui.task_type_selector() == "US1":  # nhiệm vụ US1: cùng câu hỏi và cách trả lời ở cả hai giao diện
    us1_ui.us1_task("atlas", data.load_panel(), data.load_episodes(3.0))
    rui.session_log(True)
    st.stop()  # nhiệm vụ nghiên cứu: không hiện điều khiển ở thanh bên (nước, khoảng thời gian) để khỏi nhầm với ca đang làm

case = rui.select_case(rd, "atlas")
if case is None:
    st.stop()
i = rp.row_index(rd, case.country, case.month)

tab1, tab2, tab3 = st.tabs(["Chuỗi thời gian", "Bản đồ trạng thái", "Giai đoạn tương tự"])
with tab1:
    st.plotly_chart(vr.series_fig(rp.history(rd, i), case.study), key=f"rp_series_{case.key}", width="stretch")
with tab2:
    meta = data.load_pca_meta()["blind"]
    ss = rp.map_view(rd, i)
    fig = vmap.state_space_fig(ss, pd.DataFrame(), meta["explained"], "phase", None, case.country, ss.date.max(), 24, False, None,
                               anonymize=case.study)
    st.plotly_chart(fig, key=f"rp_map_{case.key}", width="stretch")
    lf = rp.current_lift(rd, i)
    if pd.notna(lf["lift"]):
        st.markdown(f"**Neighborhood Lift ở tháng này: {lf['lift']:.2f}** (khoảng qua k = 10–50: {lf['lo']:.2f}–{lf['hi']:.2f}; "
                    f"tỷ lệ nền π = {lf['pi']:.3f}; chỉ dùng láng giềng đã biết kết quả). 1 = bằng tỷ lệ nền.")
    st.caption("Chấm xám là các tháng chưa biết kết quả (12 tháng gần nhất). Đây là số liệu mô tả vùng lân cận trong quá khứ, không phải dự báo.")
with tab3:
    names = data.country_names()
    an = rp.analog_table(rd, i)
    show = pd.DataFrame({
        "Giai đoạn": [f"Nước {chr(65 + n)}, cách đây {m} tháng" if case.study else f"{names[c]} {d:%Y-%m}"
                      for n, (c, d, m) in enumerate(zip(an.country, an.date, an.months_ago, strict=True))],
        "Khoảng cách (không gian gốc)": an.distance.round(2),
        "Khởi phát khủng hoảng trong 12 tháng sau đó?": an.outcome,
        "Sau bao lâu (tháng)": an.months_to_onset.astype("Int64"),
        "EMP cao nhất 12 tháng sau (1 = ngưỡng 3σ)": an.peak_emp_ratio.round(2)})
    st.dataframe(show, hide_index=True, width="stretch")
    st.caption("5 giai đoạn lịch sử gần nhất, mỗi nước một giai đoạn, chỉ lấy từ những tháng đã biết kết quả; cùng quy tắc loại láng giềng như Lift "
               "(không lấy cùng nước trong ±12 tháng, cùng làn sóng, hay tháng khủng hoảng/hậu khủng hoảng). "
               "Hai cột cuối cho biết giai đoạn đó kết thúc ra sao: khởi phát sau bao lâu, và áp lực ngoại hối lên cao tới đâu so với ngưỡng 3σ "
               "trong 12 tháng sau nó (dưới 1 là có áp lực nhưng chưa tới ngưỡng). Cả hai đều đã xảy ra trước tháng đang xem.")
    if not case.study:
        st.download_button("Tải ghi chú bằng chứng cho báo cáo (Markdown)", rp.evidence_note(rd, i, names).encode("utf-8"),
                           f"bang_chung_{case.country}_{case.month}.md", "text/markdown", key=f"rp_note_{case.key}")

rui.answer_and_reveal(rd, case, i)
rui.session_log(case.study)
if not case.study:  # chế độ nghiên cứu: ẩn điều khiển thanh bên, tránh người tham gia nhầm nước ở thanh bên với nước của ca
    ui.sidebar_controls()
