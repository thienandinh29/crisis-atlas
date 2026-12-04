"""Trang Before/After: biểu đồ mặc định (12 đường tỷ giá chồng nhau) đặt cạnh Exposure Matrix (module 2).

Biểu đồ "trước" cố ý dùng mặc định: một đường mỗi nước, bảng màu mặc định của Plotly, trục tuyến tính, không đánh dấu sự kiện.
Chỉ có một việc làm cho công bằng: quy về 100 tại 1995-01 (nếu không, đồng peso và đồng baht không cùng một thang).
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from crisis_atlas.config import PROCESSED_DIR


def load_fx() -> pd.DataFrame:
    return pd.read_csv(PROCESSED_DIR / "fx_reserves.csv", parse_dates=["date"])


def default_fx_fig(fxr: pd.DataFrame, names: dict[str, str], log_axis: bool = False) -> go.Figure:
    """12 đường tỷ giá nội tệ/USD (tăng = mất giá), quy về 100 tại tháng đầu; mọi thứ khác là mặc định."""
    d = fxr[fxr.country.isin(names)].sort_values(["country", "date"]).copy()
    d["index"] = d.groupby("country")["fx"].transform(lambda s: 100 * s / s.iloc[0])
    d["Nước"] = d.country.map(names)
    fig = px.line(d, x="date", y="index", color="Nước", labels={"index": "Tỷ giá (1995-01 = 100)", "date": ""})
    fig.update_layout(height=420, margin=dict(l=10, r=10, t=30, b=10))
    if log_axis:
        fig.update_yaxes(type="log")
    return fig


# Mỗi dòng: (vấn đề của biểu đồ mặc định, quyết định thiết kế ở CRISIS ATLAS, lý do)
DECISIONS = [
    ("12 đường chồng lên nhau, đường Argentina, Thổ Nhĩ Kỳ, Brazil kéo thang làm các nước còn lại thành một vệt phẳng",
     "Một hàng riêng cho mỗi nước, mọi hàng chung một thang màu",
     "Tách theo hàng bỏ chồng lấn; chung thang màu giữ được so sánh giữa các nước (Munzner: so sánh bằng vị trí và màu trên cùng thang)."),
    ("Trục là giá trị thô của tỷ giá: không nói được áp lực lớn hay nhỏ so với bình thường",
     "Màu theo z-score phân kỳ, đỏ = áp lực cao, xanh = thấp",
     "Z-score biến mọi kênh về cùng đơn vị so với lịch sử; thang phân kỳ (RdBu, an toàn cho người mù màu) cho điểm 0 một nghĩa rõ ràng."),
    ("Tỷ giá chỉ cho thấy kết quả (đồng tiền mất giá), không cho thấy lực nào đẩy tới",
     "Mỗi tab là một kênh trong ma trận truyền dẫn: lực toàn cầu nhân với đúng một biến phơi nhiễm",
     "Cùng một cú sốc nhưng khác màu theo hàng cho thấy ngoại lực là tương đối; đây là chỉ báo theo giả thuyết, không phải hệ số nhân quả."),
    ("Không có dấu hiệu nào cho biết khủng hoảng bắt đầu khi nào",
     "Chấm trắng viền đen ở tháng khởi phát (EMP vượt ngưỡng 3σ), viền chấm cho các làn sóng",
     "Gắn sự kiện lên đúng ô thời gian để mắt thấy trước, sau, đồng thời với ngoại lực."),
    ("Đường mảnh, màu mặc định, 12 màu khó phân biệt, người mù màu càng khó",
     "Tên nước ở trục, không dùng chú giải màu; hover cho giá trị thô và mức phơi nhiễm",
     "Nhãn trực tiếp thay cho chú giải giảm việc nhìn qua lại giữa chú giải và đường."),
    ("Đây là hai biểu đồ cho hai câu hỏi khác nhau, không phải cùng dữ liệu vẽ đẹp hơn",
     "Giữ cả hai cạnh nhau và nói rõ",
     "Biểu đồ trước trả lời \"đồng tiền đã mất giá bao nhiêu\", Exposure Matrix trả lời \"ai hứng đòn qua kênh nào\". Nó không cho thấy hết điều biểu đồ trước cho thấy (độ lớn của mất giá)."),
]
