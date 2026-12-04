"""CRISIS ATLAS: trang chủ. Chạy: `uv run streamlit run app/Home.py`."""

import streamlit as st

from crisis_atlas.config import countries, settings

st.set_page_config(page_title="CRISIS ATLAS", layout="wide")
st.title("CRISIS ATLAS")
st.caption("Hình học của khủng hoảng: ngoại lực và hành trình của các nền kinh tế trước khi sụp đổ")

s = settings()
mode = st.sidebar.radio("Chế độ", ["Historical Atlas", "Blind Replay"])
st.sidebar.selectbox("Quốc gia", countries(), key="country")

st.markdown(
    f"""
**Câu hỏi trung tâm:** Trước khi sụp đổ, các nền kinh tế đã ở đâu, và ngoại lực đã đẩy chúng tới đó như thế nào?

- Giai đoạn: {s['period']['start']} → {s['period']['end']}
- Hiệu chỉnh (Blind Replay đóng băng): đến {s['period']['calibration_end']}
- Chế độ đang chọn: **{mode}**

Các module ở thanh bên trái. Dữ liệu chưa được tải: đây là khung app.
"""
)
