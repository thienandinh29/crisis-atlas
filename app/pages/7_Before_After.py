"""Before / After: biểu đồ mặc định (12 đường tỷ giá) đặt cạnh Exposure Matrix, kèm từng quyết định thiết kế đã sửa gì."""

import pandas as pd
import streamlit as st

from crisis_atlas.config import settings
from crisis_atlas.viz import beforeafter, data, figures, ui

st.set_page_config(page_title="Before / After", layout="wide")


@st.cache_data
def _load():
    return data.load_panel(), data.load_episodes(3.0), beforeafter.load_fx()


panel, episodes, fxr = _load()
names = data.country_names()
channels = list(settings()["transmission_channels"])

st.header("Before / After")
st.caption("Trước: biểu đồ mặc định, 12 đường tỷ giá chồng lên nhau. Sau: Exposure Matrix (Module 2). "
           "Mỗi dòng trong bảng cuối trang là một quyết định thiết kế đã sửa một lỗi của biểu đồ mặc định.")

st.subheader("Trước · 12 đường tỷ giá chồng nhau (mặc định)")
log_axis = st.checkbox("Thử trục log", value=False, key="ba_log",
                       help="Trục log giúp đọc được nhiều nước hơn nhưng vẫn là 12 đường chồng nhau.")
st.plotly_chart(beforeafter.default_fx_fig(fxr, names, log_axis), key="ba_before", width="stretch")
st.caption("Tỷ giá nội tệ/USD, 1995-01 = 100, tăng = đồng tiền mất giá. Trục tuyến tính, màu mặc định, không đánh dấu sự kiện.")

st.subheader("Sau · Exposure Matrix")
ch = st.radio("Kênh", channels, format_func=data.CHANNEL_LABELS.get, horizontal=True, key="ba_channel")
z, raw, expo = data.exposure_matrix(panel, ch)
fig = figures.exposure_fig(z, raw, expo, episodes, names, data.CHANNEL_UNITS[ch], ui.get_time_range(), ui.get_country())
st.plotly_chart(fig, key=f"ba_after_{ch}", width="stretch")
st.caption("Cùng 12 nước, cùng 1995–2024. Chấm trắng là tháng khởi phát khủng hoảng 3σ; ô cam là ngoại lực hiệu dụng cao, ô xanh dương là thấp.")
ui.sidebar_controls()

st.subheader("Mỗi quyết định thiết kế đã sửa gì")
st.table(pd.DataFrame(beforeafter.DECISIONS, columns=["Lỗi của biểu đồ mặc định", "Quyết định thiết kế", "Lý do"])
         .set_index("Lỗi của biểu đồ mặc định"))  # st.table xuống dòng, không cắt chữ như st.dataframe
