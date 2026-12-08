# Quy trình mini user study v2: nhiệm vụ US1 và US2

Bản này thay phần "Quy trình" và "Đo lường" của `docs/03_User_study.docx` (file Word đó không bị sửa; phiếu đồng ý và phiếu trả lời ở đó vẫn dùng được). Lý do cần bản mới: study nay có **hai loại nhiệm vụ**, nên thời lượng và cách ghi nhật ký đổi so với bản Word. Chỗ **[KIỂM LẠI]** là ước lượng chưa chạy thử; hãy chạy thử với 1 người trước.

Mọi câu trả lời, thời gian và độ tự tin được app ghi vào nhật ký phiên; người điều phối chỉ cần mở đúng trang, nhập mã người tham gia và lưu nhật ký (mục 5).

## 1. Hai loại nhiệm vụ

| | US2 (chuyên viên) | US1 (chiến lược) |
| --- | --- | --- |
| Câu hỏi | "Nước này, tại tháng này, có bị áp lực ngoại hối nghiêm trọng trong 12 tháng tới không?" | "Trong tháng X, theo kênh Y, 3 nước nào chịu ngoại lực hiệu dụng lớn nhất?" |
| Số nhiệm vụ mỗi giao diện | 4 (2 ca thật, 2 báo động giả) | 2 |
| Câu trả lời | Bất ổn / Ổn + độ tự tin 1–5 | Chọn đúng 3 nước + độ tự tin 1–5 |
| Chấm | Đúng/sai so với nhãn EMP 3σ | Số nước đúng (0–3) so với top 3 của Module 2 |
| CRISIS ATLAS cho xem | Blind Replay (ẩn nước và năm) | Heatmap nước × tháng của kênh + bản đồ tại tháng X |
| Baseline cho xem | Các chuỗi thời gian thô của nước đó | Biểu đồ 12 đường của kênh đó, có chú giải |
| Dữ liệu | Cùng biến, cùng giai đoạn, không có gì sau tháng được hỏi | Cùng z-score tính từ các tháng đến hết tháng X, cùng cửa sổ hiển thị 60 tháng đến hết tháng X |

Ca US2 (C1–C8) nằm ở `user_study/cases.csv` và nhiệm vụ US1 (U1–U4) ở `user_study/us1_tasks.csv`; đáp án chỉ có ở file `*_key.csv` ngoài git trên máy của bạn. **Đừng đọc đáp án cho người tham gia, đừng chụp màn hình có đáp án.**

## 2. Thiết kế 2 × 2

Mỗi người dùng cả hai giao diện (A = CRISIS ATLAS, B = baseline). Thứ tự giao diện và bộ nhiệm vụ đảo theo sơ đồ dưới (mỗi ô 2 người); app chỉ đề nghị đúng bộ của người đó ở mỗi giao diện.

| Người | Phần 1 | Phần 2 |
| --- | --- | --- |
| P1, P2 | A + S1 | B + S2 |
| P3, P4 | A + S2 | B + S1 |
| P5, P6 | B + S1 | A + S2 |
| P7, P8 | B + S2 | A + S1 |

Bộ S1 gồm 2 ca US2 thật + 2 giả (C1–C4) và nhiệm vụ US1 U1, U2; bộ S2 gồm C5–C8 và U3, U4. Thứ tự trong mỗi giao diện cố định: US2 trước, US1 sau.

## 3. Thời lượng **[KIỂM LẠI]**

Bản Word ước lượng 20 phút cho riêng US2. Với thêm 2 nhiệm vụ US1 mỗi giao diện, ước lượng khoảng **30 phút**:

| Bước | Thời gian | Nội dung |
| --- | --- | --- |
| 1 | 3 phút | Giới thiệu, ký phiếu đồng ý, nhập mã người tham gia |
| 2 | 3 phút | Hướng dẫn giao diện thứ nhất trên bài luyện tập cố định: nhập mã **P0** (không tính điểm, không vào kết quả) |
| 3 | 6 phút | 4 ca US2 với giao diện thứ nhất |
| 4 | 3 phút | 2 nhiệm vụ US1 với giao diện thứ nhất |
| 5 | 2 phút | Đổi sang giao diện thứ hai trong cùng phiên app và hướng dẫn nhanh |
| 6 | 6 phút | 4 ca US2 với giao diện thứ hai |
| 7 | 3 phút | 2 nhiệm vụ US1 với giao diện thứ hai |
| 8 | 4 phút | Hai câu hỏi mở và tải một file nhật ký cuối phiên |

Nếu buổi chạy thử vượt quá khoảng 35 phút, báo lại để giảm số nhiệm vụ US1 hoặc US2, đừng cắt ngang từng người.

## 4. Lời dẫn cho người điều phối

- "Chúng tôi đánh giá giao diện, không đánh giá bạn. Không có câu trả lời đúng hay sai về năng lực."
- "Mỗi ca bạn chỉ thấy dữ liệu đến một tháng nhất định; những gì sau tháng đó đã bị che. Hãy trả lời theo những gì bạn thấy."
- Với US2: "Chọn Bất ổn hoặc Ổn, rồi chọn mức tự tin từ 1 đến 5, rồi bấm nộp. Bạn không cần biết nước nào, năm nào."
- Với US1: "Chọn đúng 3 nước, chọn mức tự tin, rồi bấm nộp. Đáp án chỉ hiện sau khi bạn nộp, và bạn không đổi được câu trả lời."
- Không gợi ý cách đọc biểu đồ trong lúc người tham gia làm; chỉ giải thích điều khiển (thanh trượt, nút).

## 5. Việc của người điều phối trên app

1. Mở **Blind Replay** (giao diện A) hoặc **Baseline TimeSeries** (giao diện B) theo sơ đồ.
2. Chọn loại nhiệm vụ ở đầu trang (US2 là mặc định; US1 ở nút còn lại).
3. Nhập mã người tham gia (P1–P8). App tự đưa đúng bộ nhiệm vụ.
4. Bắt đầu một phiên app mới cho mỗi người. Chuyển giao diện bằng thanh bên và giữ nguyên phiên đến hết buổi để nhật ký có đủ hai phần.
5. Khi người tham gia hoàn tất cả hai giao diện, bấm **Tải nhật ký (CSV)** một lần. Lưu file chứa đủ 12 câu trả lời thành `P<n>.csv` trong `user_study/responses/` (ví dụ `P1.csv`). Thư mục này không đưa lên git.
6. Trang **Đáp ứng User Stories** gộp các file và tính kết quả theo giao diện. Nếu có hai bản xuất chứa cùng một câu trả lời, app chỉ tính một dòng cho mỗi người, giao diện, mã câu và loại nhiệm vụ.

## 6. Đo lường

- Độ chính xác (US2: đúng/sai so với nhãn EMP 3σ; US1: số nước đúng, 0–3).
- Thời gian trả lời (giây, từ lúc mở nhiệm vụ đến lúc nộp).
- Độ tự tin, thang 1–5.
- Hai câu hỏi mở, ghi tay hoặc ghi âm với sự đồng ý:
  1. "Với giao diện thứ nhất, điều gì giúp bạn quyết định nhiều nhất?"
  2. "Với giao diện thứ hai, điều gì giúp bạn quyết định nhiều nhất?"

## 7. Cách báo cáo

Chỉ mô tả: trung bình, phân bố (dot plot), trích ý kiến. Với 8 người không tuyên bố ý nghĩa thống kê. Nếu không đủ 8 người: 5 người vẫn đủ để tìm vấn đề khả dụng; khi đó báo cáo là đánh giá định tính. Kết quả giao diện mới không hơn baseline vẫn là phát hiện hợp lệ; thảo luận lý do.

Hai điều nêu thẳng khi báo cáo: (1) bộ nhiệm vụ US1 được chọn theo luật cố định đặt trong config trước khi chạy (không chọn tháng có lợi cho giao diện nào); (2) bảng giai đoạn tương tự của ATLAS dùng lịch sử của các nước khác còn baseline thì không, đó là một phần của điều được so.

## 8. Lưu ý riêng tư

- Dữ liệu ghi bằng mã P1–P8, không ghi tên.
- Giữ `user_study/cases_key.csv` và `user_study/us1_tasks_key.csv` ngoài git và ngoài tầm với của người tham gia.
- Repo đang riêng tư; chuyển về công khai chỉ sau khi chạy xong study (ca và nhiệm vụ lộ nước và tháng ở dạng chữ).

## 9. Chạy với 3 người (chốt 2026-12-08)

- Dùng mã **P1, P3, P5**. Hai người bắt đầu bằng ATLAS, một người bắt đầu bằng baseline, và mỗi tổ hợp giao diện × bộ ca có ít nhất một người. Người thứ tư (nếu có) dùng P7.
- Báo cáo là **đánh giá định tính** (mục 7), đi kèm bản walkthrough `docs/danh_gia_walkthrough.md`.
- Tài liệu cho buổi chạy: `user_study/materials/huong_dan_nguoi_tham_gia.md` (người tham gia đọc trước) và `user_study/materials/checklist_dieu_phoi.md` (người điều phối).
- Thay đổi app trước buổi chạy, theo kết quả walkthrough:
  - mã P0 mở bài luyện tập cố định;
  - chưa nhập mã thì app không hiện ca nào;
  - trong chế độ nghiên cứu, thanh bên không hiện ô chọn nước và khoảng thời gian.
