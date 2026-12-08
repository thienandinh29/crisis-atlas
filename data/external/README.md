# Dữ liệu tải tay

Các file này không tải được ổn định bằng script, đặt đúng tên vào thư mục này:

| File | Nguồn | Ghi chú |
| --- | --- | --- |
| `data_gpr_export.xls` | https://www.matteoiacoviello.com/gpr.htm | GPR theo từng nước, theo tháng |
| `kaopen_2023.xls` | https://web.pdx.edu/~ito/Chinn-Ito_website.htm | Chỉ số mở cửa tài khoản vốn Chinn–Ito |
| `SYSTEMIC_BANKING_CRISES_DATABASE_2026.xlsx` | IMF WP 2026/094 (Laeven & Valencia 2026) | Khủng hoảng **ngân hàng** theo năm, không có khủng hoảng tiền tệ; chỉ dùng đối chiếu mô tả (`scripts/compare_laeven_valencia.py`). Tên file theo `labels.cross_check.lv_file` trong config |
| `SYSTEMIC BANKING CRISES DATABASE_2018.xlsx` | IMF WP/18/206 (Laeven & Valencia 2018), https://www.imf.org/-/media/files/publications/wp/2018/datasets/wp18206.zip (giải nén) | Sheet `Crisis Years`, cột Currency Crisis: khủng hoảng **tiền tệ** theo năm, 1970–2017; dùng đối chiếu mô tả (`scripts/compare_laeven_valencia.py`). Tên file theo `labels.cross_check.lv2018_file` |

Ghi ngày tải và phiên bản vào `docs/02_Nhat_ky_du_lieu.docx`.
