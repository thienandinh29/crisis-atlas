"""Bảng màu và kiểu hình dùng chung cho mọi module. Mọi màu định nghĩa bằng HSL (H độ, S %, L %).

Nguyên tắc (kiểm bằng scripts/check_palette.py, ma trận Machado 2009 và bản xám):
- Thang phân kỳ cho z-score: XANH DƯƠNG (âm, áp lực thấp) – CAM (dương, áp lực cao) quanh một điểm giữa gần trắng.
  Cặp xanh dương–cam vẫn tách được với cả ba dạng mù màu (protan, deutan, tritan); tránh đỏ–xanh lá.
  Hai đầu có độ sáng đối xứng nên trên bản xám độ đậm = độ lớn |z|; dấu được đọc qua tiêu đề/chú giải và hover.
- Bốn pha: khác nhau chủ yếu về ĐỘ SÁNG (CIELAB L* cách nhau ≥ 15) để in xám vẫn phân biệt; kèm mã hóa dự phòng
  bằng hình dạng marker và kiểu nét (PHASE_SYMBOLS, PHASE_DASH).
- Năm kênh ngoại lực: bảng Paul Tol "muted" (thiết kế cho mù màu), viết lại bằng HSL.
- Chữ, lưới, nền: xám trung tính; mọi hình vẽ trên nền trắng với chữ tối (STYLE), kể cả khi Streamlit ở theme tối.
"""

from __future__ import annotations

import colorsys


def hsl(h: float, s: float, l: float, a: float | None = None) -> str:
    """HSL (độ, %, %) -> '#rrggbb', hoặc 'rgba(...)' nếu có độ trong suốt a."""
    r, g, b = colorsys.hls_to_rgb((h % 360) / 360, l / 100, s / 100)
    r8, g8, b8 = (round(v * 255) for v in (r, g, b))
    return f"rgba({r8},{g8},{b8},{a})" if a is not None else f"#{r8:02x}{g8:02x}{b8:02x}"


# ---------------------------------------------------------------- trung tính
TEXT = hsl(0, 0, 13)         # chữ chính: gần đen, tương phản ~16:1 trên nền trắng
TEXT_MUTED = hsl(0, 0, 38)   # chữ phụ, nhãn trục: vẫn đạt WCAG AA (~6:1) trên nền trắng
GRID = hsl(0, 0, 92)         # lưới rất nhạt: chỉ để đọc giá trị, không tranh chỗ với dữ liệu
AXIS = hsl(0, 0, 75)         # đường 0 / trục
BG = hsl(0, 0, 100)          # nền hình
NEUTRAL = hsl(0, 0, 45)      # đường dữ liệu trung tính (một chuỗi, không cần màu)
GHOST = hsl(0, 0, 45, 0.30)  # dữ liệu nền (từng đợt mờ, điểm không có Lift)

# ---------------------------------------------------------------- nhấn mạnh và sự kiện
# Màu nhấn: xanh dương đậm, khác hẳn cam/xanh nhạt của dữ liệu để làm thuộc tính tiền chú ý (vùng chọn, nước đang chọn).
ACCENT = hsl(205, 100, 35)
ACCENT_FILL = hsl(205, 100, 35, 0.07)
# Ngưỡng 3σ và tháng vượt ngưỡng: đỏ sẫm (cùng tông với pha khủng hoảng), dùng nét đứt để không phụ thuộc màu.
THRESHOLD = hsl(350, 65, 30)
ONSET_MARKER = hsl(0, 0, 7)  # chấm khởi phát: viền gần đen, ruột trắng, đọc được trên cả cam và xanh
WAVE_LINE = hsl(0, 0, 13)    # viền chấm của các làn sóng

# ---------------------------------------------------------------- thang phân kỳ cho z-score
# HSL của từng điểm neo. L của HSL được chọn sao cho độ sáng CẢM NHẬN (CIELAB L*) đối xứng: 31 / 50 / 76 / 97 / 76 / 50 / 31
# (cam ở cùng L của HSL trông sáng hơn xanh dương nhiều, nên phía cam có L của HSL thấp hơn).
DIVERGING_ANCHORS = [
    (-3, (212, 65, 30.5)),  # xanh dương đậm: áp lực thấp hơn nhiều so với bình thường
    (-2, (212, 55, 49)),
    (-1, (212, 50, 75.5)),
    (0, (40, 15, 96)),    # gần trắng, hơi ấm: "bình thường" (z = 0) gần như không có mực
    (1, (30, 80, 68.5)),
    (2, (28, 85, 39)),
    (3, (22, 85, 26)),    # cam cháy đậm: áp lực cao hơn nhiều so với bình thường
]
Z_RANGE = 3.0  # thang đối xứng ±3σ trên heatmap
DIVERGING = [[(z + Z_RANGE) / (2 * Z_RANGE), hsl(*c)] for z, c in DIVERGING_ANCHORS]  # colorscale Plotly
HIGH = hsl(*DIVERGING_ANCHORS[-2][1])   # màu "cao" dùng lẻ (vd. ghi chú)
LOW = hsl(*DIVERGING_ANCHORS[1][1])     # màu "thấp" dùng lẻ

# Thang một chiều (mật độ): xám từ trắng tới đen, không gợi ý tốt/xấu.
SEQUENTIAL_GREY = [[0, hsl(0, 0, 100)], [1, hsl(0, 0, 20)]]

# ---------------------------------------------------------------- bốn pha
PHASE_ORDER = ["normal", "pre", "crisis", "post"]
PHASE_HSL = {
    "normal": (205, 60, 84.5), # xanh nhạt, sáng nhất (L* ≈ 86): nhiều điểm nhất nên ít mực nhất
    "pre": (30, 90, 48),       # cam (L* ≈ 63): pha cần chú ý, màu nóng kéo mắt
    "post": (170, 55, 28.5),   # xanh ngọc đậm (L* ≈ 43): "đã qua", lạnh và trầm
    "crisis": (350, 65, 24.5), # đỏ sẫm, tối nhất (L* ≈ 22): nặng nhất
}
PHASE_COLORS = {k: hsl(*v) for k, v in PHASE_HSL.items()}
PHASE_COLORS["unknown"] = hsl(0, 0, 73)   # chỉ ở Blind Replay: tháng chưa biết kết quả
PHASE_SYMBOLS = {"normal": "circle", "pre": "triangle-up", "crisis": "x", "post": "square", "unknown": "circle-open"}
PHASE_DASH = {"normal": "solid", "pre": "dash", "crisis": "solid", "post": "dot", "unknown": "dot"}
PHASE_LABELS_VI = {
    "normal": "Bình thường",
    "pre": "Tiền khủng hoảng (12 tháng)",
    "crisis": "Khủng hoảng",
    "post": "Hậu khủng hoảng (6 tháng)",
    "unknown": "Chưa biết kết quả",
}

# ---------------------------------------------------------------- năm kênh ngoại lực (Paul Tol muted, viết bằng HSL)
CHANNEL_KEYS = ["E_fed_rate", "E_usd_strength", "E_risk_aversion", "E_oil", "E_geopolitics"]
CHANNEL_HSL = {
    "E_fed_rate": (250, 50, 37),       # chàm (Tol indigo #332288)
    "E_usd_strength": (199, 69, 73),   # xanh trời (Tol cyan #88CCEE)
    "E_risk_aversion": (169, 43, 47),  # xanh ngọc (Tol teal #44AA99)
    "E_oil": (60, 51, 40),             # ô liu (Tol olive #999933)
    "E_geopolitics": (348, 45, 60),    # hồng đất (Tol rose #CC6677)
}
CHANNEL_COLORS = {k: hsl(*v) for k, v in CHANNEL_HSL.items()}
# Mã hóa dự phòng cho bản in xám: 5 màu kênh gần như cùng độ sáng (ΔE xám ≈ 2), nên mỗi kênh có kiểu nét riêng
# và được ghi nhãn trực tiếp trên đường.
CHANNEL_DASH = {"E_fed_rate": "solid", "E_usd_strength": "dash", "E_risk_aversion": "dot", "E_oil": "dashdot",
                "E_geopolitics": "longdash"}

# Nhóm biến của mũi tên loading (Module 3): C ngoại lực, V dễ tổn thương, R chống chịu.
GROUP_COLORS = {"C": hsl(326, 39, 43), "V": hsl(205, 100, 35), "R": hsl(0, 0, 13)}

WAVE_BAND = hsl(0, 0, 47, 0.16)   # dải xám nhạt (cửa sổ 12 tháng được hỏi, v.v.)

# Trạng thái dữ liệu (trang "Dữ liệu & dữ liệu thiếu"): xếp theo độ sáng để in xám vẫn đọc được;
# "thiếu thật" tối nhất (thuộc tính tiền chú ý: mắt thấy ngay), "có" gần như không có mực.
MISSING_COLORS = {
    "có": hsl(0, 0, 95),
    "chưa công bố": hsl(0, 0, 76),            # xám: không phải lỗi, chỉ là chưa tới tháng công bố
    "thay bằng nguồn khác": hsl(205, 45, 52),  # xanh dương trầm: đã xử lý, khác hẳn màu nhấn ACCENT (S 100, L 35)
    "thiếu thật": hsl(0, 0, 15),
}
# % độ phủ: 100% = trắng, càng thiếu càng tối
COVERAGE_SCALE = [[0, hsl(0, 0, 15)], [0.5, hsl(0, 0, 55)], [0.9, hsl(0, 0, 85)], [1, hsl(0, 0, 97)]]


def style(fig, *, legend: bool | None = None):
    """Kiểu chung cho mọi hình Plotly: nền trắng, chữ tối, lưới rất nhạt, không viền.

    Đặt thẳng vào layout (không qua template) để theme sáng/tối của Streamlit không ghi đè màu chữ.
    """
    # Theme của Streamlit đặt màu riêng cho chữ chú giải, tiêu đề và thanh màu: phải ghi đè từng chỗ, không chỉ font chung.
    fig.update_layout(paper_bgcolor=BG, plot_bgcolor=BG, font=dict(color=TEXT, size=12),
                      title_font=dict(color=TEXT), legend=dict(font=dict(color=TEXT), title_font=dict(color=TEXT), bgcolor="rgba(0,0,0,0)"),
                      hoverlabel=dict(bgcolor=BG, font_color=TEXT))
    for tr in fig.data:  # chỉ trace đã có thang màu; chạm vào .colorbar của trace khác sẽ làm Plotly vẽ thêm thanh màu
        d = tr.to_plotly_json()
        if "colorscale" in d or "colorbar" in d:
            tr.colorbar.tickfont.color = TEXT_MUTED
            tr.colorbar.title.font.color = TEXT_MUTED
        elif isinstance(d.get("marker"), dict) and ("colorscale" in d["marker"] or "colorbar" in d["marker"]):
            tr.marker.colorbar.tickfont.color = TEXT_MUTED
            tr.marker.colorbar.title.font.color = TEXT_MUTED
    if legend is not None:
        fig.update_layout(showlegend=legend)
    fig.update_xaxes(showgrid=False, linecolor=AXIS, tickcolor=AXIS, tickfont=dict(color=TEXT_MUTED),
                     title_font=dict(color=TEXT_MUTED), zerolinecolor=AXIS)
    fig.update_yaxes(gridcolor=GRID, linecolor=AXIS, tickcolor=AXIS, tickfont=dict(color=TEXT_MUTED),
                     title_font=dict(color=TEXT_MUTED), zerolinecolor=AXIS)
    for a in fig.layout.annotations:  # tiêu đề ô và chú thích: chữ tối (nền hình đã trắng)
        if a.font is None or a.font.color is None:
            a.font.color = TEXT
    return fig
