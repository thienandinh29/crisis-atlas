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
     "Z-score biến mọi kênh về cùng đơn vị so với lịch sử; thang phân kỳ xanh dương–cam (định nghĩa bằng HSL, an toàn cho cả ba dạng mù màu) cho điểm 0 một nghĩa rõ ràng."),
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
    # ---- hạng mục 1 (màu, 2026-12-05)
    ("Thang đỏ–xanh (RdBu): đỏ–xanh lá/đỏ–xanh là cặp dễ nhầm nhất với người mù màu đỏ–lục; hai đầu không cùng độ sáng cảm nhận",
     "Thang phân kỳ xanh dương (thấp) – cam (cao), định nghĩa bằng HSL; L của HSL chỉnh để CIELAB L* đối xứng 31/50/76/97/76/50/31",
     "Xanh dương–cam tách được với protan, deutan, tritan (kiểm bằng scripts/check_palette.py, ma trận Machado 2009). L* đối xứng nên độ đậm = độ lớn |z| ở cả hai phía, kể cả trên bản xám."),
    ("4 màu pha (Okabe–Ito) gần nhau về độ sáng: in xám thì bình thường và tiền khủng hoảng gần như trùng",
     "4 pha xếp theo độ sáng (L* 86 / 63 / 43 / 22: bình thường sáng nhất, khủng hoảng tối nhất) kèm marker tròn / tam giác / chữ x / vuông",
     "Độ sáng là kênh còn lại khi in trắng đen; chênh L* nhỏ nhất 19,9 (yêu cầu ≥ 15). Marker là mã hóa dự phòng không phụ thuộc màu."),
    ("5 kênh ngoại lực chỉ khác nhau về màu; trên bản xám chúng gần như cùng một màu (ΔE ≈ 2)",
     "Giữ bảng Paul Tol (muted, viết lại bằng HSL) và thêm kiểu nét riêng cho từng kênh",
     "Bảng Tol tốt cho mù màu nhưng không cho in xám; kiểu nét giữ được phân biệt khi mất màu."),
    ("Tiêu đề ô và chữ trục màu tối nằm trên nền tối khi Streamlit ở theme tối",
     "Mọi hình dùng chung hàm style(): nền trắng, chữ gần đen (tương phản ~16:1), chữ phụ xám 38% (~6:1), lưới xám 92%",
     "Hình là một \"tấm\" nền trắng đọc được ở cả hai theme; màu đặt thẳng vào layout nên theme Streamlit không ghi đè."),
    ("Module 4: chú giải nằm dưới lưới ô, chồng lên tiêu đề trục ngang",
     "Đưa chú giải lên trên lưới ô",
     "Không có chữ chồng chữ; chú giải nằm ngay chỗ mắt đọc đầu tiên."),
]
