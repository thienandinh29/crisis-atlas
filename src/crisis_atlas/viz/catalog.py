"""Danh mục biến (phân loại theo kiểu dữ liệu) và sơ đồ quy trình, cho trang "Dữ liệu & dữ liệu thiếu".

Kiểu dữ liệu theo thang đo (Stevens) cộng hai kiểu đặc biệt của môn học:
- Định danh: tên/nhãn không có thứ tự (quốc gia, làn sóng, pha).
- Thứ tự: có thứ tự nhưng khoảng cách không có nghĩa (ngưỡng 2σ < 3σ).
- Khoảng: hiệu có nghĩa nhưng 0 không phải "không có gì" (z-score, thay đổi, chỉ số chuẩn hóa).
- Tỉ lệ: có điểm 0 thật, tỉ số có nghĩa (VIX, dự trữ, tỷ giá, nợ/dự trữ).
- Thời gian: tháng (khóa thời gian của mọi chuỗi).
- Không gian: mã ISO-3 của quốc gia (vị trí trên bản đồ).
"""

from __future__ import annotations

from .colors import ACCENT, NEUTRAL, hsl

COLUMNS = ["Biến", "Nhóm", "Kiểu dữ liệu", "Nguồn", "Tần suất", "Đơn vị"]

VARIABLES = [
    ("Quốc gia (mã ISO-3)", "khóa", "Định danh; Không gian", "config/settings.yaml", "—", "mã 3 chữ"),
    ("Tháng", "khóa", "Thời gian", "—", "tháng", "YYYY-MM"),
    ("Thay đổi lãi suất Fed", "G", "Khoảng", "FRED FEDFUNDS", "tháng", "điểm %"),
    ("Sức mạnh USD (Δlog NEER danh nghĩa rộng)", "G", "Khoảng", "BIS M.N.B.US", "tháng", "log"),
    ("VIX", "G", "Tỉ lệ", "FRED VIXCLS (trung bình ngày)", "tháng", "điểm chỉ số"),
    ("Giá dầu Brent (Δlog)", "G", "Khoảng", "FRED POILBREUSDM", "tháng", "log"),
    ("Rủi ro địa chính trị (GPR riêng từng nước)", "G", "Tỉ lệ", "Caldara & Iacoviello", "tháng", "chỉ số"),
    ("Nợ nước ngoài ngắn hạn / dự trữ", "B", "Tỉ lệ", "World Bank WDI; BIS cho KOR, MYS, CHL", "năm (trễ 12 tháng)", "%"),
    ("Mở cửa tài khoản vốn (Chinn–Ito ka_open)", "B", "Khoảng", "Chinn & Ito", "năm (trễ 18 tháng)", "0 (đóng) – 1 (mở)"),
    ("Nhập khẩu ròng nhiên liệu / GDP (có dấu)", "B", "Tỉ lệ (có dấu)", "WDI (tính từ 5 chuỗi)", "năm (trễ 12 tháng)", "tỉ lệ GDP"),
    ("Tăng tín dụng tư nhân / GDP", "V", "Khoảng", "WDI FD.AST.PRVT.GD.ZS", "năm (trễ 12 tháng)", "điểm % GDP"),
    ("Lạm phát", "V", "Khoảng", "WDI CPI; Argentina: chỉ số giảm phát GDP", "năm (trễ 12 tháng)", "%/năm"),
    ("Cán cân vãng lai / GDP", "V", "Tỉ lệ (có dấu)", "WDI", "năm (trễ 12 tháng)", "% GDP"),
    ("Dự trữ (số tháng nhập khẩu)", "R", "Tỉ lệ", "WDI", "năm (trễ 12 tháng)", "tháng"),
    ("Thay đổi dự trữ 12 tháng (tới tháng trước)", "R", "Khoảng", "IMF IL", "tháng", "log tỉ số"),
    ("Thay đổi tỷ giá 12 tháng (tới tháng trước)", "R", "Khoảng", "IMF ER", "tháng", "log tỉ số"),
    ("Ngoại lực hiệu dụng (5 kênh)", "E", "Khoảng", "tính: lực × phơi nhiễm theo ma trận kênh", "tháng", "z-score khi vẽ"),
    ("Tỷ giá nội tệ/USD (cuối kỳ)", "nhãn", "Tỉ lệ", "IMF ER", "tháng", "nội tệ/USD"),
    ("Dự trữ ngoại hối (không gồm vàng)", "nhãn", "Tỉ lệ", "IMF IL", "tháng", "USD"),
    ("Chỉ số áp lực ngoại hối (EMP)", "nhãn", "Khoảng", "tính từ tỷ giá và dự trữ", "tháng", "không thứ nguyên"),
    ("Ngưỡng khủng hoảng (2σ, 3σ)", "nhãn", "Thứ tự", "config (chốt từ đầu)", "—", "σ"),
    ("Pha (bình thường / tiền khủng hoảng / khủng hoảng / hậu khủng hoảng)", "nhãn", "Định danh", "tính từ EMP", "tháng", "—"),
    ("Làn sóng khủng hoảng (1997, 2008, …)", "nhãn", "Định danh", "config", "—", "—"),
    ("Neighborhood Lift", "kết quả", "Tỉ lệ", "tính trên không gian gốc", "tháng", "lần so với tỷ lệ nền"),
]

_PIPELINE_DOT = """
digraph G {
  rankdir=TB; nodesep=0.35; ranksep=0.3;
  node [shape=box, style="rounded,filled", fillcolor="@BG@", color="@LINE@", fontname="Helvetica", fontsize=12, width=2.6];
  edge [color="@EDGE@", arrowsize=0.7];
  dl   [label="1. Tải về\\nFRED, BIS, IMF, WDI\\n+ GPR, Chinn–Ito (tải tay)\\nscripts/download_data.py"];
  cov  [label="2. Kiểm độ phủ\\n(cổng 1)\\nscripts/check_coverage.py"];
  clean[label="3. Làm sạch, thay nguồn\\nBIS thay WDI (KOR, MYS, CHL)\\ndeflator thay CPI (ARG)"];
  lag  [label="4. Căn độ trễ công bố\\nnăm Y dùng từ 12/Y + trễ\\nchỉ điền xuôi"];
  emp  [label="5. Nhãn EMP\\nσ hiệu chỉnh 1995–2005\\nngưỡng 3σ (2σ độ nhạy)"];
  eff  [label="6. Ngoại lực hiệu dụng\\nlực × phơi nhiễm\\n(ma trận kênh)"];
  ss   [label="7. Không gian trạng thái\\nchuẩn hóa + PCA\\nhistorical / blind (đóng băng 2005)"];
  lift [label="8. Neighborhood Lift\\n+ ablation B / C / D\\nscripts/build_analysis.py"];
  app  [label="9. Dashboard\\nStreamlit, 5 module\\n+ baseline, user study", fillcolor="@HIBG@", color="@HI@"];
  dl -> cov -> clean -> lag;
  lag -> emp; lag -> eff;
  emp -> ss; eff -> ss;
  ss -> lift -> app;
  emp -> app [style=dashed];
}
"""


def pipeline_dot() -> str:
    """Sơ đồ quy trình (Graphviz DOT) với màu lấy từ colors.py; bước cuối (dashboard) dùng màu nhấn."""
    return (_PIPELINE_DOT.replace("@BG@", hsl(0, 0, 95)).replace("@LINE@", hsl(0, 0, 62)).replace("@EDGE@", NEUTRAL)
            .replace("@HIBG@", hsl(205, 60, 92)).replace("@HI@", ACCENT))
