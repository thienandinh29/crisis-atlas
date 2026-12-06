"""Trang Before/After: từng cặp "trước / sau", mỗi cặp sửa một lỗi thiết kế cụ thể theo một nguyên tắc nêu rõ.

Mọi bản "trước" được VẼ LẠI từ cùng dữ liệu bằng cùng hàm vẽ, chỉ đổi đúng một quyết định thiết kế (cờ của hàm vẽ),
nên khác biệt giữa hai bản là do thiết kế, không do dữ liệu. Không tính lại phân tích.
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from crisis_atlas.config import PROCESSED_DIR


def load_fx() -> pd.DataFrame:
    return pd.read_csv(PROCESSED_DIR / "fx_reserves.csv", parse_dates=["date"])


def default_fx_fig(fxr: pd.DataFrame, names: dict[str, str], log_axis: bool = False) -> go.Figure:
    """Cặp 1 · trước: 12 đường tỷ giá nội tệ/USD (tăng = mất giá), quy về 100 tại tháng đầu; mọi thứ khác là mặc định.

    Cố ý giữ mặc định của Plotly (màu, chú giải, trục tuyến tính, không đánh dấu sự kiện). Việc duy nhất làm cho công bằng là
    quy về 100 tại 1995-01, nếu không đồng peso và đồng baht không cùng một thang.
    """
    d = fxr[fxr.country.isin(names)].sort_values(["country", "date"]).copy()
    d["index"] = d.groupby("country")["fx"].transform(lambda s: 100 * s / s.iloc[0])
    d["Nước"] = d.country.map(names)
    fig = px.line(d, x="date", y="index", color="Nước", labels={"index": "Tỷ giá (1995-01 = 100)", "date": ""})
    fig.update_layout(height=420, margin=dict(l=10, r=10, t=30, b=10))
    if log_axis:
        fig.update_yaxes(type="log")
    return fig


MONTHLY_LABELS = {"fed": "Lãi suất Fed (Δ tháng, điểm %)", "usd": "Sức mạnh USD (Δlog tháng NEER)",
                  "oil": "Giá dầu Brent (Δlog tháng)"}


def monthly_spectrum(spec: pd.DataFrame, panel: pd.DataFrame) -> pd.DataFrame:
    """Cặp 2 · trước: phổ lực với Fed, USD, dầu ở dạng THAY ĐỔI THEO THÁNG (như Module 1 trước 2026-12-05).

    Lấy đúng các cột theo tháng đã có trong panel (giống nhau ở mọi nước nên lấy một nước); VIX và GPR giữ nguyên.
    z-score trên toàn lịch sử như Module 1.
    """
    one = panel[panel.country == panel.country.iloc[0]].set_index("date").sort_index()
    out = spec.copy().set_index("date")
    for key, col in (("fed", "d_fed_funds"), ("usd", "dlog_usd_neer"), ("oil", "dlog_brent")):
        raw = one[col].reindex(out.index)
        out[f"raw_{key}"] = raw
        out[f"z_{key}"] = (raw - raw.mean()) / raw.std()
    return out.reset_index()


LEGACY_DIVERGING = "RdBu_r"  # Cặp 4 · trước: thang đỏ–xanh dùng đến 2026-12-05

# Mỗi cặp: tiêu đề nói phát hiện chính, lỗi thiết kế được sửa, nguyên tắc áp dụng.
PAIRS = {
    "fx_vs_matrix": dict(
        title="12 đường tỷ giá chồng nhau chỉ thấy Argentina và Thổ Nhĩ Kỳ; Exposure Matrix tách từng nước và từng kênh",
        error="Chồng lấn (overplotting) và thang bị vài nước cực đoan chiếm hết; chú giải 12 màu tách rời khỏi đường.",
        principle="Tách theo hàng (small multiples dạng heatmap), chung một thang màu; mã hóa sự kiện lên đúng ô thời gian."),
    "monthly_vs_12m": dict(
        title="Theo tháng, lực toàn cầu trông như mã vạch; theo 12 tháng, các đợt Fed thắt chặt 2004–06, 2017–18, 2022 hiện thành khối",
        error="Nhiễu tần số cao che mất xu hướng: mắt không thấy được \"tích tụ\" vì mỗi cột đổi màu liên tục.",
        principle="Chọn dạng dữ liệu theo nhiệm vụ (Munzner): câu hỏi của Module 1 là \"tích tụ khi nào\" nên hiển thị thay đổi tích lũy 12 tháng. Ma trận truyền dẫn vẫn dùng thay đổi theo tháng."),
    "legend_vs_labels": dict(
        title="Với chú giải tách rời, mắt phải đi lại 5 lần; với nhãn trực tiếp, mỗi đường mang tên ngay ở đầu cuối",
        error="Chú giải tách rời: phải ghép màu và kiểu nét với tên ở chỗ khác; tốn chỗ, chồng lên trục.",
        principle="Ghi nhãn trực tiếp (Tufte: bớt mực không mang dữ liệu; Gestalt: tính gần giữa nhãn và đường)."),
    "red_overload": dict(
        title="Đỏ từng mang hai nghĩa, \"áp lực cao\" và \"khủng hoảng\"; nay cam là áp lực, đỏ sẫm chỉ dành cho khủng hoảng và ngưỡng 3σ",
        error="Một màu, hai nghĩa: trên heatmap đỏ = ngoại lực cao, ở Module 3 và Blind Replay đỏ sẫm = khủng hoảng / ngưỡng.",
        principle="Nhất quán ngữ nghĩa màu trên toàn dashboard; thang xanh dương–cam định nghĩa bằng HSL với độ sáng cảm nhận đối xứng."),
}

# Bảng quyết định: (lỗi của bản trước, quyết định thiết kế, lý do)
DECISIONS = [
    ("12 đường chồng lên nhau, đường Argentina, Thổ Nhĩ Kỳ, Brazil kéo thang làm các nước còn lại thành một vệt phẳng",
     "Một hàng riêng cho mỗi nước, mọi hàng chung một thang màu",
     "Tách theo hàng bỏ chồng lấn; chung thang màu giữ được so sánh giữa các nước (Munzner: so sánh bằng vị trí và màu trên cùng thang)."),
    ("Trục là giá trị thô của tỷ giá: không nói được áp lực lớn hay nhỏ so với bình thường",
     "Màu theo z-score phân kỳ, cam = áp lực cao, xanh dương = thấp",
     "Z-score biến mọi kênh về cùng đơn vị so với lịch sử; thang phân kỳ cho điểm 0 (bình thường) gần như không có mực."),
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
    ("Thang đỏ–xanh dương (RdBu): đỏ cũng là màu của pha khủng hoảng và ngưỡng 3σ ở module khác, nên một màu mang hai nghĩa; "
     "màu được chọn theo tên bảng, không kiểm soát được độ sáng",
     "Thang phân kỳ xanh dương (thấp) – cam (cao), định nghĩa bằng HSL; L của HSL chỉnh để CIELAB L* đối xứng 31/50/76/97/76/50/31",
     "Đỏ sẫm chỉ còn nghĩa \"khủng hoảng / ngưỡng\". Xanh dương–cam tách được với protan, deutan, tritan (scripts/check_palette.py, "
     "ma trận Machado 2009). L* đối xứng nên độ đậm = độ lớn |z| ở cả hai phía, kể cả trên bản xám. (RdBu vốn cũng khá an toàn "
     "với mù màu; lý do đổi là nghĩa của màu đỏ và việc kiểm soát độ sáng.)"),
    ("4 màu pha (Okabe–Ito) gần nhau về độ sáng: in xám thì bình thường và tiền khủng hoảng khó tách",
     "4 pha xếp theo độ sáng (L* 86 / 63 / 43 / 22: bình thường sáng nhất, khủng hoảng tối nhất) kèm marker tròn / tam giác / chữ x / vuông",
     "Độ sáng là kênh còn lại khi in trắng đen; chênh L* nhỏ nhất 19,9 (yêu cầu ≥ 15). Marker là mã hóa dự phòng không phụ thuộc màu."),
    ("5 kênh ngoại lực chỉ khác nhau về màu; trên bản xám chúng gần như cùng một màu (ΔE ≈ 2)",
     "Giữ bảng Paul Tol (muted, viết lại bằng HSL) và thêm kiểu nét riêng cho từng kênh",
     "Bảng Tol tốt cho mù màu nhưng không cho in xám; kiểu nét giữ được phân biệt khi mất màu."),
    ("Tiêu đề ô và chữ chú giải màu tối nằm trên nền tối khi Streamlit ở theme tối",
     "Mọi hình dùng chung hàm style(): nền trắng, chữ gần đen (tương phản ~16:1), chữ phụ xám 38% (~6:1), lưới xám 92%",
     "Hình là một \"tấm\" nền trắng đọc được ở cả hai theme; màu đặt thẳng vào layout (kể cả chú giải và thanh màu) nên theme Streamlit không ghi đè."),
    ("Module 4: chú giải nằm dưới lưới ô, chồng lên tiêu đề trục ngang",
     "Bỏ chú giải, ghi nhãn trực tiếp (hạng mục 2)",
     "Không có chữ chồng chữ; tên kênh nằm ngay ở đầu đường."),
    # ---- hạng mục 2 (dữ liệu-mực, 2026-12-05)
    ("Module 1: Fed, USD, dầu ở dạng thay đổi theo tháng trông như mã vạch",
     "Hiển thị thay đổi 12 tháng (chỉ để vẽ; ma trận kênh vẫn dùng thay đổi theo tháng)",
     "Nhiệm vụ của module là \"ngoại lực tích tụ khi nào\": biến tích lũy cho thấy khối liền, bớt nhiễu thị giác."),
    ("Module 4 và hàng ngoại lực của Blind Replay: chú giải 5 kênh tách rời khỏi đường",
     "Nhãn trực tiếp (Fed, USD, VIX, Dầu, GPR) ở đầu cuối đường, cùng màu với đường, giãn cách để không chồng nhau",
     "Tufte: bớt mực không mang dữ liệu; Gestalt: tính gần giữa nhãn và đường."),
    ("Module 2: chú giải chỉ có một mục (chấm khởi phát) chiếm một hàng dưới hình",
     "Bỏ chú giải; chú thích dưới hình đã giải thích chấm trắng",
     "Một mục chú giải không mang thêm thông tin nhưng chiếm chỗ của dữ liệu."),
    ("Lưới dọc và lưới ngang đậm trên mọi biểu đồ thời gian",
     "Bỏ lưới dọc (trục thời gian), giữ lưới ngang rất nhạt (xám 92%); bản đồ PCA giữ lưới nhạt cả hai trục",
     "Lưới chỉ để đọc giá trị trên trục cần đọc; lưới đậm là mực không mang dữ liệu."),
    # ---- hạng mục 8 (nhiệm vụ US1, 2026-12-05)
    ("Bản baseline cho US2 chỉ có chuỗi của một nước, không thể trả lời \"3 nước nào chịu ngoại lực lớn nhất\"",
     "Nhiệm vụ US1 của baseline là biểu đồ 12 đường thông thường của cùng kênh, cùng cửa sổ 60 tháng, cùng z-score, có chú giải màu (bảng ColorBrewer Paired, 12 màu khác nhau)",
     "Công bằng giữa hai giao diện: cùng dữ liệu, cùng thời điểm bị che, chỉ khác cách trình bày; biểu đồ 12 đường là cách đọc thông dụng nhất, và dùng 12 màu khác nhau để baseline không bị thiệt vì trùng màu."),
    ("Nhiệm vụ US1 có thể bị chọn theo hướng làm ATLAS trông tốt (tháng đẹp, kênh dễ)",
     "Luật chọn cố định trong config trước khi chạy (4 kênh khác nhau, tháng trong 2006–2023, loại làn sóng 2008 và 2020, khoảng cách hạng 3 và hạng 4 ít nhất 0,3, cách nhau 12 tháng, hạt giống cố định); đáp án tính từ ma trận Module 2 và để ngoài git",
     "Tháng 2008 và 2020 làm nhiều nước cùng nóng nên đáp án dễ đoán theo tin tức; khoảng cách 0,3 loại ca có đáp án mơ hồ. Luật và hạt giống cố định thì người ngoài chạy lại ra đúng bộ nhiệm vụ."),
    ("Ở Module 3 bấm vào điểm trên bản đồ PCA không đổi nước (chế độ kéo là \"select\")",
     "Đặt chế độ kéo là \"pan\" và clickmode \"event+select\"",
     "Streamlit ép clickmode về \"event\" khi dragmode là select hoặc lasso, làm cú bấm không chọn được; đã kiểm tra trên trình duyệt: bấm điểm Mexico 2016-04 đổi nước ở thanh bên sang Mexico."),
    # ---- đối chiếu nhãn với Laeven & Valencia (2026-12-06)
    ("Đối chiếu với L&V chỉ cho ra hai con số khớp/không khớp (9/13, 8/24), không nói được vì sao lệch",
     "Trang \"Đối chiếu nhãn\": một biểu đồ phân tán mỗi sự kiện một điểm (x = tỷ giá tăng nhiều nhất trong 12 tháng, y = EMP cao nhất so với ngưỡng 3σ), "
     "vạch ngưỡng 3σ, 2σ và mốc 30% chia bốn góc",
     "Bốn góc là bốn câu trả lời (cả hai thấy, chỉ L&V, chỉ EMP do dao động nhỏ, chỉ EMP dù tỷ giá tăng mạnh); vị trí trên hai trục chung so sánh được mọi "
     "sự kiện cùng lúc. Trục x dùng thang log vì mức tăng trải từ 4% tới 508%."),
    ("Chỉ nhìn EMP thì không biết đợt nào do tỷ giá, đợt nào do dự trữ",
     "Hình chi tiết ba tầng chung trục thời gian: EMP/ngưỡng; EMP tách thành phần do tỷ giá và phần do dự trữ (cộng lại bằng tầng trên); tỷ giá tăng trong "
     "12 tháng với mốc 30%; dải xám = năm L&V ghi khủng hoảng",
     "Tách thành phần cho thấy ngay đợt Chile 2007-08 do dự trữ giảm 15% trong một tháng khi tỷ giá đứng yên. Tầng dưới cùng đơn vị với định nghĩa của L&V "
     "nên đặt được cạnh nhau. Hai đường của tầng giữa khác cả màu lẫn nét, có nhãn trực tiếp thay cho chú giải (chú giải chung đè lên nhãn năm L&V)."),
    ("Biểu tượng rỗng (hình thoi) của nhóm \"chỉ L&V\" biến mất trên hình",
     "Đặt màu marker bằng màu viền, không phải màu nền; có test",
     "Ký hiệu \"-open\" của Plotly vẽ viền bằng marker.color; màu nền trắng làm điểm vô hình, trong khi đó lại là nhóm cần xem nhất."),
]
