"""Module 1 · Global Force Spectrum: ngoại lực tích tụ khi nào?"""

import pandas as pd
import streamlit as st

from crisis_atlas.config import settings
from crisis_atlas.features.panel import SPECTRUM_FORCES
from crisis_atlas.viz import data, figures, ui

st.set_page_config(page_title="Global Force Spectrum", layout="wide")


@st.cache_data
def _load():
    spec = data.load_spectrum()
    eps = data.load_episodes(3.0)
    return spec, eps, data.onset_counts(eps, pd.DatetimeIndex(spec["date"]))


spec, episodes, onsets = _load()
now = ui.blind_now()
if now is not None:  # Blind Replay: đứng ở tháng `now`, chuẩn hóa đóng băng đến calibration_end, không có gì sau `now`
    spec = data.spectrum_as_of(spec, now)
    episodes = episodes[episodes.onset <= now]
    onsets = data.onset_counts(episodes, pd.DatetimeIndex(spec["date"]))
st.header("1 · Global Force Spectrum")
st.caption("Ngoại lực tích tụ khi nào? Mỗi hàng là một lực toàn cầu, mỗi cột là một tháng; cam = áp lực cao hơn bình thường, "
           "xanh dương = thấp hơn (z-score trên toàn lịch sử, cắt ở ±3). Viền chấm là các làn sóng khủng hoảng; "
           "thanh dưới là số nước (trong 12 nước) có khởi phát khủng hoảng 3σ ở tháng đó.")
if now is not None:
    st.info(f"**Chế độ Blind Replay: bạn đang đứng ở tháng {now:%Y-%m}.** Không hiện tháng nào sau đó, kể cả các đợt khởi phát. "
            f"Z-score chuẩn hóa trên 1995 → {data.calibration_end():%Y-%m} rồi đóng băng. Đổi tháng đứng bằng thanh \"Đến tháng\" ở thanh bên.")

fig = figures.force_spectrum_fig(spec, onsets, ui.get_time_range())
event = st.plotly_chart(fig, key="m1_chart", on_select="rerun", selection_mode=("box",), width="stretch")
if ui.apply_selection(event, "m1"):
    st.rerun()
ui.sidebar_controls()  # sau apply_selection để lựa chọn trên biểu đồ cập nhật được thanh trượt

a, b = ui.get_time_range()
sel = spec[(spec.date >= a) & (spec.date <= b)]
n_on = int(((episodes.onset >= a) & (episodes.onset <= b)).sum())
st.subheader(f"Khoảng đang chọn: {a:%Y-%m} → {b:%Y-%m}")
left, right = st.columns([3, 2])
with left:
    tbl = pd.DataFrame({"Lực": [SPECTRUM_FORCES[k][0] for k in SPECTRUM_FORCES],
                        "z trung bình": [round(sel[f"z_{k}"].mean(), 2) for k in SPECTRUM_FORCES],
                        "z lớn nhất": [round(sel[f"z_{k}"].max(), 2) for k in SPECTRUM_FORCES]})
    st.dataframe(tbl, hide_index=True, width="stretch")
with right:
    st.metric("Số đợt khởi phát khủng hoảng (3σ) trong khoảng", n_on)
    st.caption("Kéo một hộp ngang trên heatmap để chọn khoảng thời gian; Module 2 sẽ tô sáng đúng khoảng này.")

with st.expander("Cách đọc và giới hạn"):
    st.markdown(
        "- Chế độ Historical Atlas: z-score tính trên toàn lịch sử 1995–2024, chỉ dùng để phân tích hồi cứu. "
        "Chế độ Blind Replay: chuẩn hóa đóng băng đến hết giai đoạn hiệu chỉnh và không hiện gì sau tháng đang đứng.\n"
        "- Lãi suất Fed, USD và dầu được vẽ ở dạng **thay đổi 12 tháng** để thấy sự tích tụ; VIX và GPR vẽ ở dạng mức. "
        "Ma trận kênh truyền dẫn (Module 2) vẫn dùng thay đổi theo tháng của các lực này.\n"
        "- Dầu có thể là áp lực với nước nhập khẩu nhưng là lợi với nước xuất khẩu: xem Module 2 để thấy dấu theo từng nước.\n"
        f"- Làn sóng theo cấu hình: {', '.join(settings()['waves'])}. Một phần đáng kể các đợt khởi phát nằm ngoài các làn sóng này.")
