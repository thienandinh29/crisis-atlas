"""Bảng màu dùng thống nhất ở mọi module (thân thiện người mù màu).

- Phân kỳ cho z-score: ColorBrewer RdBu (đỏ = áp lực cao), thuộc nhóm an toàn cho người mù màu.
- Bốn màu phân loại cho bốn pha, lấy theo Okabe–Ito (trừ crisis dùng đỏ sẫm để khác biệt về độ sáng).
"""

DIVERGING = "RdBu_r"          # tên thang màu Plotly/Matplotlib; đảo để đỏ = cao
Z_RANGE = 3.0                  # đối xứng ±3σ trên heatmap

PHASE_ORDER = ["normal", "pre", "crisis", "post"]
PHASE_COLORS = {
    "normal": "#56B4E9",  # xanh da trời
    "pre": "#E69F00",     # cam
    "crisis": "#8B1A2B",  # đỏ sẫm
    "post": "#009E73",    # xanh lục
}
PHASE_COLORS["unknown"] = "#BBBBBB"   # chỉ dùng ở Blind Replay: tháng chưa biết kết quả
PHASE_LABELS_VI = {
    "normal": "Bình thường",
    "pre": "Tiền khủng hoảng (12 tháng)",
    "crisis": "Khủng hoảng",
    "post": "Hậu khủng hoảng (6 tháng)",
    "unknown": "Chưa biết kết quả",
}

WAVE_BAND = "rgba(120,120,120,0.16)"   # dải dọc cho các làn sóng khủng hoảng
ONSET_MARKER = "#111111"
