"""Giải thích chỉ số bằng lời thường cho người không chuyên (cải tiến sau mini user study, 2026-12-09).

Người tham gia (cả ba không chuyên về kinh tế, tài chính) góp ý: trang có nhiều chỉ số mà không biết chỉ số nào là gì, và nên ghi rõ
chỉ số nào tăng là hại, giảm là lợi (docs/ket_qua_user_study.md). Đây là nguồn duy nhất cho nhãn chiều trên tiêu đề biểu đồ và bảng
"Các chỉ số nghĩa là gì?" ở trang Blind Replay và trang Baseline; hai giao diện dùng đúng một bảng để vẫn công bằng.

Chiều: "up" = tăng là xấu, "down" = giảm là xấu, "mixed" = tùy nước hoặc không tốt xấu theo một chiều.
"""

from __future__ import annotations

TAG = {"up": "↑ xấu", "down": "↓ xấu", "mixed": "tùy nước"}

# khóa: tên cột trong dữ liệu -> (tên dễ hiểu, nghĩa bằng lời thường, chiều)
INDICATORS: dict[str, tuple[str, str, str]] = {
    "fx_idx": ("Tỷ giá nội tệ/USD", "Cần bao nhiêu nội tệ để đổi 1 USD. Tăng nghĩa là đồng nội tệ mất giá.", "up"),
    "reserves_idx": ("Dự trữ ngoại hối", "Lượng ngoại tệ ngân hàng trung ương đang giữ để đỡ tỷ giá. Giảm mạnh là đang bị rút để chống đỡ.", "down"),
    "emp_ratio": ("Áp lực ngoại hối (EMP) so với ngưỡng",
                  "Gộp mất giá và mất dự trữ thành một số. Chạm 1 (vạch đỏ) là khủng hoảng theo định nghĩa của đồ án.", "up"),
    "fed_funds": ("Lãi suất Fed (Mỹ)", "Fed tăng lãi suất thì vay bằng USD đắt hơn, tiền dễ rút khỏi nước mới nổi.", "up"),
    "vix": ("VIX (độ sợ hãi của thị trường)", "Nhà đầu tư càng lo sợ thì VIX càng cao, họ càng bán tài sản rủi ro như nước mới nổi.", "up"),
    "brent": ("Giá dầu", "Có hại cho nước nhập khẩu dầu, có lợi cho nước xuất khẩu dầu.", "mixed"),
    "usd_neer": ("Sức mạnh đồng USD", "USD mạnh lên thì các khoản nợ bằng USD nặng hơn với nước mới nổi.", "up"),
    "gpr_country": ("Rủi ro địa chính trị", "Mức căng thẳng chính trị, xung đột liên quan tới nước đó trên báo chí.", "up"),
    "st_ext_debt_to_reserves": ("Nợ nước ngoài ngắn hạn so với dự trữ",
                                "Nợ phải trả trong 1 năm so với lượng ngoại tệ đang có. Trên 100% là nợ nhiều hơn tiền dự trữ.", "up"),
    "chinn_ito_kaopen": ("Độ mở cửa dòng vốn", "0 là đóng, 1 là mở. Mở hơn thì vốn vào ra dễ, nên dễ bị rút đi khi thị trường sợ hãi.",
                         "mixed"),
    "net_fuel_pct": ("Nhập khẩu ròng nhiên liệu so với GDP", "Dương là nước nhập khẩu nhiên liệu: giá dầu tăng thì thiệt.", "mixed"),
    "credit_growth": ("Tín dụng tư nhân tăng thêm", "Vay mượn trong nước tăng quá nhanh thường là dấu hiệu bong bóng.", "up"),
    "inflation": ("Lạm phát", "Giá cả tăng nhanh làm đồng tiền mất giá trị và khó giữ tỷ giá.", "up"),
    "current_account": ("Cán cân vãng lai so với GDP",
                        "Âm nghĩa là tiêu nhiều ngoại tệ hơn kiếm được, phải đi vay hoặc hút vốn để bù.", "down"),
    "reserves_months_imports": ("Dự trữ đủ bao nhiêu tháng nhập khẩu", "Càng ít tháng thì càng ít \"đệm\" khi có cú sốc.", "down"),
    "lift": ("Neighborhood Lift", "Trong các tháng quá khứ giống hiện tại nhất, tỷ lệ có khủng hoảng sau đó gấp mấy lần bình thường. "
             "1 = như bình thường. Lift thấp không có nghĩa là an toàn: khủng hoảng có thể ập đến không báo trước.", "up"),
    "forces": ("Ngoại lực theo 5 kênh",
               "Áp lực từ bên ngoài (Fed, USD, VIX, giá dầu, địa chính trị) nhân với mức nước đó bị ảnh hưởng. Trên 0 là cao hơn bình thường.",
               "up"),
}


def titled(key: str, title: str) -> str:
    """Tiêu đề biểu đồ kèm nhãn chiều, ví dụ "Dự trữ ngoại hối (đầu cửa sổ = 100) · ↓ xấu"."""
    return f"{title} · {TAG[INDICATORS[key][2]]}"


def guide_rows(keys: list[str]) -> list[dict[str, str]]:
    """Các dòng cho bảng "Các chỉ số nghĩa là gì?", theo đúng thứ tự `keys`."""
    word = {"up": "tăng là xấu", "down": "giảm là xấu", "mixed": "tùy nước"}
    return [{"Chỉ số": INDICATORS[k][0], "Nghĩa": INDICATORS[k][1], "Chiều": word[INDICATORS[k][2]]} for k in keys]
