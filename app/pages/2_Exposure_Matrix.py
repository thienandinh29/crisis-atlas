"""Module 2 · Exposure Matrix: ai hứng đòn nặng nhất, qua kênh nào?"""

import streamlit as st

from crisis_atlas.config import settings
from crisis_atlas.viz import data, figures, ui

st.set_page_config(page_title="Exposure Matrix", layout="wide")


@st.cache_data
def _load():
    return data.load_panel(), data.load_episodes(3.0)


panel, episodes = _load()
names = data.country_names()
channels = list(settings()["transmission_channels"])

st.header("2 · Exposure Matrix")
st.caption("Ai hứng đòn nặng nhất, qua kênh nào? Cùng một cú sốc toàn cầu nhưng màu khác nhau theo hàng, vì mỗi nước phơi nhiễm khác nhau. "
           "Mỗi tab là một kênh trong ma trận truyền dẫn; chấm trắng viền đen là tháng khởi phát khủng hoảng (3σ). "
           "Ô đậm là ngoại lực hiệu dụng cao (cam) hoặc thấp (xanh dương) so với mọi nước-tháng của cùng kênh.")

tabs = st.tabs([data.CHANNEL_LABELS[c] for c in channels])
changed = False
for ch, tab in zip(channels, tabs, strict=True):
    with tab:
        z, raw, expo = data.exposure_matrix(panel, ch)
        st.markdown(f"**Cơ chế:** {settings()['transmission_channels'][ch]['mechanism']}")
        fig = figures.exposure_fig(z, raw, expo, episodes, names, data.CHANNEL_UNITS[ch],
                                   ui.get_time_range(), ui.get_country())
        ev = st.plotly_chart(fig, key=f"m2_{ch}", on_select="rerun", selection_mode=("box", "points"), width="stretch")
        changed = ui.apply_selection(ev, f"m2_{ch}", set_country=True) or changed
if changed:
    st.rerun()
ui.sidebar_controls()

a, b = ui.get_time_range()
st.subheader(f"Khoảng đang chọn: {a:%Y-%m} → {b:%Y-%m}")
cols = st.columns(len(channels))
for ch, col in zip(channels, cols, strict=True):
    z, _, _ = data.exposure_matrix(panel, ch)
    with col:
        st.markdown(f"**{data.CHANNEL_LABELS[ch]}**")
        st.caption("3 nước chịu áp lực lớn nhất trong khoảng chọn")
        st.dataframe(figures.top_exposed(z, (a, b), names), hide_index=True, width="stretch")

with st.expander("Cách đọc và giới hạn"):
    st.markdown(
        "- Ngoại lực hiệu dụng = lực toàn cầu của tháng × mức phơi nhiễm **đã công bố** (trễ 12–18 tháng); đây là chỉ báo áp lực theo giả thuyết, "
        "không phải hệ số nhân quả.\n"
        "- Tab giá dầu: nước nhập khẩu ròng nhiên liệu và nước xuất khẩu có dấu ngược nhau (xuất khẩu ròng thì giá dầu tăng là lợi).\n"
        "- Nợ ngắn hạn của Hàn Quốc, Malaysia, Chile lấy từ số liệu ngân hàng BIS (hẹp hơn định nghĩa của World Bank), "
        "nên hai kênh Fed và USD của ba nước này kém chắc chắn hơn.\n"
        "- Chọn một ô hoặc một hàng để đổi quốc gia đang chọn (viền xanh); kéo hộp để đổi khoảng thời gian.")
