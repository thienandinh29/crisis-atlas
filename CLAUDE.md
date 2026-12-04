# CRISIS ATLAS: ghi chú cho người và AI làm việc trong repo

Đồ án trực quan hóa, **chỉ mô tả, không dự báo**. Đề xuất gốc: `docs/references/proposal_original.md`.

## Môi trường
- Python 3.11 qua uv: `uv sync`, chạy mọi thứ bằng `uv run ...`.
- Test: `uv run pytest`. Lint: `uv run ruff check .`. App: `uv run streamlit run app/Home.py`.

## Quy tắc không được phá
- Mọi tham số (giai đoạn, ngưỡng EMP, k, làn sóng, ma trận kênh) nằm trong `config/settings.yaml`; không viết cứng.
- Ngưỡng 3σ là kịch bản chính, 2σ chỉ để phân tích độ nhạy. Không đổi ngưỡng để có thêm sự kiện.
- Blind Replay: fit chuẩn hóa/PCA đến `calibration_end` rồi đóng băng; không dùng dữ liệu sau tháng đang xem, kể cả nhãn và láng giềng chưa đủ thời gian quan sát.
- Biến năm chỉ có từ tháng công bố (độ trễ trong config), không nội suy ngược.
- Mỗi lực toàn cầu chỉ nhân với đúng một biến phơi nhiễm theo `transmission_channels`.
- Neighborhood Lift tính trên không gian đặc trưng gốc, loại láng giềng cùng nước ±12 tháng và cùng làn sóng. Làn sóng của một dòng = làn sóng của đợt khởi phát kế tiếp (`lift.wave_rule: onset`, chính); làn sóng theo lịch chỉ là độ nhạy. Ở Blind Replay dòng truy vấn chỉ được dùng làn sóng theo lịch (khởi phát kế tiếp của nó là tương lai).
- Chỉ số mở cửa vốn Chinn–Ito dùng cột `ka_open` (0–1), không dùng `kaopen` chuẩn hóa (giá trị âm làm VIX đổi dấu).
- Dữ liệu trong `data/` không commit; phải tái lập được bằng `scripts/download_data.py`.

## Nhật ký bắt buộc
Mọi việc đã làm phải ghi vào `log.md` (mục mới ở cuối: làm gì, file nào, chưa kiểm chứng gì) và cập nhật trạng thái/quyết định/câu hỏi mở trong `plan.md`.
Ghi ngay sau mỗi mốc, không để đến cuối phiên. Người dùng đọc hai file này để biết đang làm gì.

## Tài liệu
File Word ở `docs/` được dựng khung bằng `scripts/make_docs.py`. Sau khi người dùng đã sửa tay thì **không chạy lại** script đó (sẽ ghi đè), trừ khi họ yêu cầu.
