# Chất lượng bảng quốc gia–tháng

1995-01 → 2024-12, 12 nước + VNM minh họa, 26 cột.

## Số ô thiếu theo nước (12 nước chính)

Tổng số ô thiếu: 0

Không thiếu ô nào.

## Nguồn nợ ngắn hạn/dự trữ (số tháng dùng WDI vs BIS)

| country   |   BIS |   WDI |
|:----------|------:|------:|
| ARG       |     0 |   360 |
| BRA       |     0 |   360 |
| CHL       |   360 |     0 |
| IDN       |     0 |   360 |
| IND       |     0 |   360 |
| KOR       |   360 |     0 |
| MEX       |     0 |   360 |
| MYS       |   360 |     0 |
| PHL       |     0 |   360 |
| THA       |     0 |   360 |
| TUR       |     0 |   360 |
| ZAF       |    11 |   349 |

## Quy tắc thời gian

- Biến năm Y chỉ có từ tháng (12/Y + độ trễ): {'wdi': 12, 'bis_composite': 12, 'chinn_ito': 18}.
- Ngoại lực hiệu dụng E = lực toàn cầu tháng t × phơi nhiễm đã công bố (trễ ≥ 12 tháng).
- `fx_chg_12m_lag1`, `reserves_chg_12m_lag1` chỉ dùng tháng ≤ t−1; nhóm này phải bỏ ra để kiểm tra độ nhạy.
