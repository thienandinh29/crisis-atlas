"""CRISIS ATLAS: trang chủ. Chạy: `uv run streamlit run app/Home.py`."""

import streamlit as st

from crisis_atlas.config import settings
from crisis_atlas.viz import ui

st.set_page_config(page_title="CRISIS ATLAS", layout="wide")
st.title("CRISIS ATLAS")
st.caption("Hình học của khủng hoảng: ngoại lực và hành trình của các nền kinh tế trước khi sụp đổ")

s = settings()
ui.sidebar_controls()
mode = ui.MODE_LABELS[ui.get_mode()]

st.markdown(
    f"""
**Câu hỏi trung tâm:** Trước khi sụp đổ, các nền kinh tế đã ở đâu, và ngoại lực đã đẩy chúng tới đó như thế nào?

- Giai đoạn: {s['period']['start']} → {s['period']['end']}
- Hiệu chỉnh (Blind Replay đóng băng): đến {s['period']['calibration_end']}
- Chế độ đang chọn: **{mode}**

| Module | Trạng thái |
| --- | --- |
| 1 · Global Force Spectrum | có dữ liệu |
| 2 · Exposure Matrix | có dữ liệu |
| 3 · Economic State Space | có dữ liệu |
| 4 · Crisis Fingerprint | có dữ liệu |
| 5 · Blind Replay | có dữ liệu |
| Baseline · chuỗi thời gian (đối chứng cho user study) | có dữ liệu |
| Before / After · biểu đồ mặc định so với Exposure Matrix | có dữ liệu |

Khoảng thời gian và quốc gia chọn ở thanh bên được dùng chung giữa các module.
"""
)
