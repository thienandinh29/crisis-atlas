# Đánh giá bằng walkthrough (không có người tham gia), 2026-12-08

Hướng đã chốt: **kết hợp**. Bản walkthrough này có trước, sau đó thêm kết quả của khoảng 3 người thật.
Đây là đánh giá của chuyên gia, cụ thể là chính người làm đồ án (Claude, theo yêu cầu của bạn). Nó **không đo được độ chính xác hay thời gian của người dùng**, chỉ tìm chỗ giao diện có thể làm người dùng hiểu sai hoặc bị kẹt.

## 1. Cách làm

- **Phương pháp:** cognitive walkthrough (Wharton và cộng sự, 1994). Với mỗi bước của nhiệm vụ, người đánh giá trả lời bốn câu hỏi:
  1. Người dùng có biết mình cần làm gì không?
  2. Họ có thấy điều khiển đúng không?
  3. Họ có hiểu điều khiển đó dẫn tới kết quả mình muốn không?
  4. Sau khi làm, họ có biết mình đã làm đúng không?
- **Nhân vật giả định:** sinh viên kinh tế hoặc tài chính. Biết tỷ giá, dự trữ, lãi suất Fed. Không biết PCA, z-score, Neighborhood Lift, EMP.
- **Nhiệm vụ:** US2 (nước này có bất ổn trong 12 tháng tới không) và US1 (3 nước nào chịu ngoại lực lớn nhất), trên cả hai giao diện.
- **Dữ liệu dùng:** bài luyện tập cố định (mã P0: ca Hàn Quốc 2014-06; US1 kênh "USD mạnh" tháng 2014-12), không dùng 8 ca chính.
- **Cách chạy:** đi qua thật trong trình duyệt (trang 5 và 6, chế độ nghiên cứu) và bằng AppTest.
- **Giới hạn:** người đánh giá biết cách app hoạt động và biết đáp án, nên dễ đánh giá thấp những chỗ khó hiểu. Kết quả này bổ sung cho 3 người thật, không thay thế.

## 2. Các bước của nhiệm vụ

| Bước | ATLAS (trang 5) | Baseline (trang 6) |
| --- | --- | --- |
| Mở nhiệm vụ | Người điều phối chọn loại nhiệm vụ, bật chế độ nghiên cứu, nhập mã | Như ATLAS |
| Đọc dữ liệu US2 | 3 tab: Chuỗi thời gian, Bản đồ trạng thái (kèm số Lift), Giai đoạn tương tự (5 giai đoạn gần nhất, có kết quả của chúng) | 15 biểu đồ nhỏ, mỗi biến một biểu đồ, 60 tháng |
| Đọc dữ liệu US1 | Heatmap nước × tháng (cột tháng được hỏi có viền) và bản đồ đúng tháng đó | Một biểu đồ 12 đường, 12 màu, có chú giải |
| Trả lời | US2: chọn Bất ổn / Ổn và độ tự tin, bấm "Mở kết quả". US1: chọn đúng 3 nước và độ tự tin, bấm "Nộp" | Như ATLAS |
| Phản hồi | Kết quả hiện ngay; câu trả lời bị khóa | Như ATLAS |

## 3. Phát hiện

Mức độ: **cao** (làm hỏng dữ liệu study), **vừa** (dễ làm người dùng hiểu sai), **thấp** (gây khó chịu).

| # | Phát hiện | Câu hỏi bị trượt | Mức | Xử lý |
| --- | --- | --- | --- | --- |
| W1 | Tải lại trang (F5) hoặc mở trang bằng đường dẫn sẽ mất mã người tham gia và nhật ký phiên. Khi chưa có mã, app hiện **ngay nhiệm vụ thật** (US1 hiện U1; US2 hiện C1), nên người tham gia có thể thấy trước nhiệm vụ. | 4 | cao | **Đã sửa:** chưa nhập mã thì app không hiện ca nào, chỉ nhắc nhập mã. Có test. Việc mất nhật ký khi tải lại không sửa được trong app, nên danh sách việc của người điều phối có quy tắc "không tải lại trang" và "tải nhật ký sau mỗi phần". |
| W2 | Không có bài luyện tập cố định. Mỗi người có thể được hướng dẫn trên một ca khác, và ca đó có thể trùng ca chính. | 1 | vừa | **Đã sửa:** mã P0 mở bài luyện tập cố định ở cả hai giao diện (config `user_study.practice`, khác mọi ca và nhiệm vụ chính). Nhật ký của P0 bị loại khi tổng hợp. Có test. |
| W3 | Trong chế độ nghiên cứu, thanh bên vẫn hiện "Quốc gia: Thái Lan" và thanh trượt thời gian. Người tham gia có thể tưởng ca đang làm là Thái Lan, dù tên nước đã bị ẩn. | 1, 3 | vừa | **Đã sửa:** trong chế độ nghiên cứu, trang 5 và 6 không hiện các điều khiển đó ở thanh bên. Danh sách trang vẫn còn để chuyển giao diện. |
| W4 | Lời giới thiệu trang 5 và dòng Lift dùng từ chuyên môn: PCA, "pseudo-real-time", 3σ, z-score, "k = 10–50", "tỷ lệ nền π". Nhân vật giả định không hiểu các từ này. | 3 | vừa | Không đổi chữ trong app (để hai giao diện và ảnh trong báo cáo không đổi). Thay vào đó, tờ hướng dẫn cho người tham gia giải thích bằng lời thường (`user_study/materials/huong_dan_nguoi_tham_gia.md`). |
| W5 | Thông tin riêng của ATLAS nằm ở tab 2 và tab 3. Tab mở sẵn là "Chuỗi thời gian", trông gần giống baseline. Người tham gia không bấm sang tab khác thì ATLAS không khác baseline bao nhiêu. | 2 | vừa | Bài luyện tập yêu cầu mở cả 3 tab. Người điều phối ghi lại người tham gia có mở tab 2, tab 3 ở các ca chính không (cột trong danh sách việc). Không ép mở tab, vì đó là một phần của điều được so. |
| W6 | Baseline US1: tìm 3 đường cao nhất trong 12 đường ở một tháng thường phải rê chuột để đọc giá trị. ATLAS có bản đồ đúng tháng đó. | 2 | thấp | Đây là khác biệt có chủ đích giữa hai giao diện. Lời dẫn cho phép rê chuột ở cả hai giao diện, nói giống nhau. |
| W7 | Bảng "Nhật ký phiên" dưới trang có tính cả ca luyện tập (ví dụ "đúng 0%"). | 4 | thấp | Không ảnh hưởng kết quả vì P0 bị loại khi tổng hợp. Người điều phối nói trước rằng con số đó tính cả bài luyện tập. |
| W8 | Ở Module 2 (ngoài study), lần bấm đầu vào bản đồ đôi khi chỉ hiện tooltip. | 2 | thấp | Không thuộc nhiệm vụ study. Chưa sửa; ghi lại. |

## 4. Mỗi giao diện hỗ trợ US1, US2 tới đâu (dự đoán của người đánh giá, chưa đo)

- **US2, ATLAS:** có thêm hai loại thông tin mà baseline không có: vị trí so với các tháng trước khủng hoảng (bản đồ, Lift) và kết cục của các giai đoạn tương tự. Bất lợi: cần hiểu Lift và phải tự mở tab (W4, W5).
- **US2, Baseline:** quen mắt hơn, nhưng 15 biểu đồ không có điểm so sánh với lịch sử nước khác. Người dùng phải tự đoán "bao nhiêu là cao".
- **US1, ATLAS:** heatmap và bản đồ cho thấy thứ hạng ở một tháng gần như ngay lập tức. Dự đoán US1 sẽ dễ hơn rõ rệt.
- **US1, Baseline:** 12 đường chồng nhau, 12 màu. Dự đoán chậm hơn và dễ nhầm màu.

Đây là giả thuyết để đối chiếu với 3 người thật, không phải kết quả.

## 5. Ghi vào báo cáo như thế nào

- Trang 11 và chương đánh giá: "Đánh giá gồm (a) walkthrough của người làm đồ án theo phương pháp cognitive walkthrough, và (b) mini user study với 3 người (thay cho 8 người theo đề xuất). Chỉ mô tả, không kiểm định."
- Nêu W1–W3 là lỗi tìm được nhờ walkthrough và đã sửa **trước** khi chạy với người thật.
- Nêu giới hạn: người đánh giá là người làm đồ án; 3 người không đủ để so sánh định lượng giữa hai giao diện.
