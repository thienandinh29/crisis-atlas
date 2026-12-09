# Danh sách việc của người điều phối (3 người)

Quy trình đầy đủ ở `user_study/protocol_us1_us2.md`. Danh sách này để in ra hoặc mở bên cạnh trong buổi.

## Ba người, ba mã

Dùng **P1, P3, P5** (theo sơ đồ 2 × 2 trong `config/settings.yaml`). Với ba mã này, hai người bắt đầu bằng ATLAS và một người bắt đầu bằng baseline; mỗi tổ hợp giao diện × bộ ca có ít nhất một người.

| Mã | Phần 1 | Phần 2 |
| --- | --- | --- |
| P1 | ATLAS (trang 5), bộ S1 | Baseline (trang 6), bộ S2 |
| P3 | ATLAS (trang 5), bộ S2 | Baseline (trang 6), bộ S1 |
| P5 | Baseline (trang 6), bộ S1 | ATLAS (trang 5), bộ S2 |

Có thêm người thứ tư thì dùng P7.

## Trước buổi

- [ ] Máy có `user_study/cases_key.csv` và `user_study/us1_tasks_key.csv` (thiếu thì US1 không chấm được).
- [ ] `user_study/responses/` không còn file cũ của lần chạy thử.
- [ ] Mở PowerShell **ở thư mục chính của đồ án** (`D:\anthien\lmao\ProjectK`, không phải thư mục `.claude\worktrees\…`, vì ở đó không có file đáp án) và chạy `uv run streamlit run app/Home.py`. Mở trang 5 và trang 6 một lần cho app nạp xong dữ liệu. Nếu trang US1 hiện ô đỏ "không có … us1_tasks_key.csv" thì dừng lại: app đang chạy sai thư mục.
- [ ] In tờ hướng dẫn `huong_dan_nguoi_tham_gia.md` và phiếu đồng ý (`docs/03_User_study.docx`).
- [ ] Đóng mọi tab hoặc cửa sổ có đáp án.

## Trong buổi (khoảng 30 phút)

1. [ ] Người tham gia đọc tờ hướng dẫn và ký phiếu đồng ý.
2. [ ] Mở **một tab trình duyệt mới** tại trang chủ app. Từ đây chỉ chuyển trang bằng **thanh bên**; **không tải lại trang**, không gõ đường dẫn.
3. [ ] **Luyện tập** trên giao diện của phần 1:
   - Trang 5 hoặc 6, US2, bật "Chế độ nghiên cứu", nhập mã **P0**, Enter.
   - Ở trang 5: bảo người tham gia mở cả 3 tab (Chuỗi thời gian, Bản đồ trạng thái, Giai đoạn tương tự).
   - Trả lời, "Mở kết quả". Rồi chọn US1 (vẫn mã P0), chọn 3 nước, "Nộp".
   - Chỉ giải thích điều khiển, không giải thích cách đọc để ra đáp án.
4. [ ] Nhập mã thật (ví dụ **P3**) và Enter. Kiểm tra dòng "Người điều phối: …" ghi đúng bộ.
5. [ ] US2: làm 4 ca theo thứ tự trong ô "Ca". Sau đó US1: 2 nhiệm vụ.
6. [ ] **Tải nhật ký (CSV)** ngay, lưu thành `P3_phan1.csv` trong `user_study/responses/` (bản dự phòng nếu lỡ mất phiên).
7. [ ] Dùng thanh bên chuyển sang giao diện phần 2. Luyện tập nhanh với P0 (một ca US2), rồi nhập lại mã thật.
8. [ ] US2 4 ca, US1 2 nhiệm vụ.
9. [ ] **Tải nhật ký (CSV)**, lưu thành `P3.csv`. File này phải có 12 dòng của P3, cộng các dòng P0 (P0 tự bị loại khi tổng hợp). Hai file của cùng một người không bị tính trùng.
10. [ ] Hỏi hai câu hỏi mở, ghi lại gần nguyên văn.

Ghi chú quan sát cho mỗi người (ghi tay):

| Mã | Ở trang 5 có mở tab "Bản đồ trạng thái"? | Có mở tab "Giai đoạn tương tự"? | Chỗ bị kẹt hoặc hỏi lại | Ý kiến câu 1 | Ý kiến câu 2 |
| --- | --- | --- | --- | --- | --- |
| P1 | | | | | |
| P3 | | | | | |
| P5 | | | | | |

## Nếu có sự cố

- **Lỡ tải lại trang:** phiên bị mất, và app không còn nhớ ca nào đã làm. Bật lại chế độ nghiên cứu, nhập lại mã thật, rồi chỉ làm tiếp các ca **chưa làm**. Câu trả lời của các ca đã làm vẫn còn nếu đã tải file `_phan1`. Ghi lại sự cố.
- **App báo chưa có mã:** đúng như thiết kế, vì chưa nhập mã thì không hiện ca nào để người tham gia không thấy trước nhiệm vụ.

## Sau buổi

- [ ] Mở trang 11 "Đáp ứng User Stories", kiểm tra số người tăng thêm 1.
- [ ] Sau người cuối: gửi cho Claude ghi chú quan sát (không gửi tên) để viết phần kết quả và cập nhật mức "Chưa đánh giá".
