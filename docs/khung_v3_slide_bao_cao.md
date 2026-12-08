# Khung v3 cho slide và báo cáo (2026-12-09)

Khung này thay cho cách kể theo kiểu bài nghiên cứu (Q1, Q2, Q3) của bản v2. Bản v3 kể theo **hai người dùng** (giám đốc rủi ro, rồi chuyên viên), đúng cách mục 2.3 của rubric chấm. Mỗi mục rubric có một chỗ rõ ràng.

Tài liệu này chỉ là khung. Nó **không sửa** slide đã đăng, file Word báo cáo hay kịch bản v2. Cách áp dụng ở mục 4.

Số liệu trong khung đều đã có trong repo và đã có test: kịch bản Fed (`tests/test_defense_v2.py`), kịch bản hai vai (`tests/test_us1_role.py`, `tests/test_us2_role.py`). Không có con số mới.

## 1. Mạch kể

Một mạch duy nhất, dùng chung cho slide và báo cáo:

1. **Bài toán:** ngoại lực toàn cầu đè lên ai, và lịch sử nói gì? Đồ án chỉ mô tả, không dự báo.
2. **Hai người dùng:**
   - US1 (giám đốc rủi ro) cần biết lực nào đang tích tụ và nước nào hứng nặng nhất.
   - US2 (chuyên viên) xem từng nước trong danh sách đó, so với các giai đoạn lịch sử tương tự.
3. **Dữ liệu và thiết kế** phục vụ hai việc đó, và **không rò rỉ tương lai** (chế độ Blind Replay ở Module 1, 2, 3, 5).
4. **Chạy thật ở 2/2018**, đứng ở tháng đó, không thấy tương lai:
   - US1 lập danh sách: Thổ Nhĩ Kỳ, Hàn Quốc, Chile, Argentina, Nam Phi.
   - US2 cảnh báo Argentina: đúng, khủng hoảng 8/2018.
   - US2 bỏ sót Thổ Nhĩ Kỳ, cũng khủng hoảng 8/2018.
   - Đối chiếu 3/2022: danh sách của US1 bỏ sót Chile (khủng hoảng 6/2022).
5. **Trên toàn mẫu, căn cứ yếu:** tháng tiền khủng hoảng chồng lên tháng bình thường. Vì vậy app là công cụ để nhìn và thu hẹp, không phải máy báo động.
6. **Đánh giá và giới hạn:** đi qua app theo nhiệm vụ và theo vai, sửa các lỗi trước khi có người dùng (Module 1–3 lộ tương lai ở chế độ Blind; nhiệm vụ hiện ra trước khi nhập mã); user study với 3 người (định tính); bảy giới hạn đã chốt.

Câu đố mở màn giữ nguyên ca Thổ Nhĩ Kỳ 2/2018 và trở thành sợi chỉ của cả bài. Đến slide 8, khán giả thấy chính bằng chứng lịch sử của app cũng nói "không đủ căn cứ" cho ca này.

## 2. Khung slide (10 phút, 14 slide)

| # | Mã slide | Thông điệp (tiêu đề là một câu khẳng định) | Hình chính | Nguồn trong repo | Thời gian | Rubric |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | cover | CRISIS ATLAS: ngoại lực và hành trình của các nền kinh tế trước khủng hoảng | Tên, người làm, GVHD **[CẦN ĐIỀN]** | — | 0' | — |
| 2 | quiz | Đứng ở 2/2018, tương lai bị che: Thổ Nhĩ Kỳ có bất ổn trong 12 tháng tới? | Blind Replay, ca TUR 2018-02 | trang 5 | 45" | (mở màn) |
| 3 | roles | Hai người dùng, hai việc: chọn nước cần xem (US1), rồi viết cảnh báo có căn cứ (US2) | Hai user story nguyên văn, "chỉ mô tả, không dự báo" | `viz/stories.py` | 45" | 1.2 |
| 4 | data | 12 nước × 360 tháng từ 6 nguồn công khai, nhãn EMP 3σ, không dùng tương lai | Sơ đồ quy trình; EMP dạng hai thành phần (KLR 1998); đóng băng chuẩn hóa đến 2005 | `item3_pipeline_light.jpg`, trang 8 | 1' | 1.1 |
| 5 | design | Năm module nối nhau theo đúng thứ tự làm việc của hai vai | Hai wireframe; mỗi câu hỏi gắn một nhóm biểu đồ | `wireframe_us1.png`, `wireframe_us2.png`, trang 10 | 45" | 1.3 |
| 6 | us1-force | Vai 1 · Lực nhỏ: Fed chỉ tăng từ 1,04% lên 1,91% (z cao nhất 0,68) | Module 1, dải Fed 2017–18 | `item1_m1_light.jpg` | 45" | 2.3 (chuỗi thời gian) |
| 7 | us1-who | Vai 1 · Nhưng đè lệch: Argentina 157%, Thổ Nhĩ Kỳ 89% nợ ngắn hạn/dự trữ | Module 2 tab Fed, bản đồ, danh sách theo dõi 2/2018 | trang 2 (Blind Replay, đứng ở 2018-02) **[ẢNH MỚI]** | 1' | 2.3 (không gian) |
| 8 | us2-analogs | Vai 2 · Lịch sử của Argentina đáng lo (Lift 5,15; 2/5 giai đoạn giống đã khủng hoảng), của Thổ Nhĩ Kỳ thì không (Lift 0) | Blind Replay, tab Giai đoạn tương tự, dải Lift qua k | trang 5 **[ẢNH MỚI]** | 1' | 2.2 (bất định) |
| 9 | outcome | Ghép hai vai: 2018 bắt đúng Argentina, sót Thổ Nhĩ Kỳ; 2022 danh sách sót Chile | Bảng của trang 11 ở hai tháng | trang 11 **[ẢNH MỚI]** | 1' | 2.3 (đáp ứng US) |
| 10 | evidence | Trên toàn mẫu, tháng tiền khủng hoảng chồng lên tháng bình thường | Forest plot (ablation); phân phối Lift | `item5_forest_dark.jpg`, `item4_lift_distribution_dark.jpg` | 1' | 2.2 |
| 11 | craft | Thiết kế để đọc đúng: màu an toàn với người mù màu, dữ liệu thiếu hiện rõ, bất định luôn đi kèm | Ba ảnh nhỏ | `palette_check.png`, `item3_coverage_light.jpg`, cặp before/after | 30" | 2.1, 2.3 (thiếu) |
| 12 | evaluation | Đi qua app trước khi có người dùng đã tìm và sửa lỗi; 3 người dùng thật nói gì | Các lỗi đã sửa (Module 1–3 lộ tương lai ở chế độ Blind; lộ nhiệm vụ khi chưa nhập mã); kết quả 3 người **[CẦN ĐIỀN]** | `docs/danh_gia_walkthrough.md`, log 2026-12-08 và 12-09, trang 11 | 45" | 2.3 |
| 13 | limits | Bảy giới hạn đã chốt và cố ý không làm thêm | Bảng 7 dòng | kịch bản v2 mục 3 | 30" | — |
| 14 | end | Mô tả, không dự báo: app thu hẹp nơi cần nhìn, không thay người ra quyết định | Link app và repo **[CẦN ĐIỀN]** | — | 15" | — |

Tổng 10'. Slide 7–9 là phần chính (3 phút).

**So với deck v2:**
- **Giữ:** cover, quiz, fed-force, fed-exposure (thành us1-who), evidence, limits, end.
- **Bỏ khỏi luồng chính, chuyển sang slide dự phòng:** fed-contrast (phần 2022 đã nằm ở slide 9), map 10/2008, fingerprint.
- **Mới:** roles, data, design, us2-analogs, outcome, craft, evaluation.

**Slide dự phòng (sau slide kết, dùng khi bị hỏi):**

| Mã | Dùng khi hội đồng hỏi | Nguồn |
| --- | --- | --- |
| b-contrast | "Năm 2022 Fed tăng mạnh hơn nhiều thì sao?" | kịch bản v2 mục 2; slide fed-contrast cũ |
| b-map2008 | "Bản đồ có cho thấy lây lan không?" | `item6_map_2008-10_light.jpg` |
| b-fingerprint | "Các làn sóng có giống nhau không?" | `item1_m4_light.jpg` (1997: 6 đợt, 2008: 7 đợt) |
| b-labels | "Nhãn EMP có đáng tin không?" | trang 12; L&V 2018: 9/13; Chile 8/2007 do ngân hàng rút tiền gửi đô la |
| b-sensitivity | "Ngưỡng 2σ thì sao?" | Module 4 chế độ "Nặng vs chỉ vượt 2σ" |

## 3. Khung báo cáo

Chương theo thứ tự rubric (giữa kỳ rồi cuối kỳ), kết quả nghiên cứu đặt sau phần thiết kế. Cột "Có sẵn ở" cho biết nội dung đã có trong báo cáo v2 hoặc trong repo; **[MỚI]** là phần chưa có trong file Word v2.

| Chương / mục | Nội dung | Có sẵn ở | Rubric |
| --- | --- | --- | --- |
| **Tóm tắt** (1 trang) | Bài toán, hai vai, năm module, kết quả 2/2018 của hai vai, căn cứ yếu trên toàn mẫu, giới hạn | v2 Tóm tắt (viết lại theo hai vai) | — |
| **1. Bối cảnh và bài toán** | | | 1.1 |
| 1.1 Bối cảnh | Khủng hoảng tiền tệ ở nước mới nổi, ngoại lực toàn cầu | v2 1.1 | 1.1 |
| 1.2 Câu hỏi và phạm vi | Câu hỏi trung tâm; 12 nước, 1995–2024; **chỉ mô tả, không dự báo** | v2 1.2, 1.4 | 1.1 |
| 1.3 Đóng góp | Kênh truyền dẫn, bản đồ trạng thái + Lift, giai đoạn tương tự, Blind Replay, đánh giá theo vai | v2 1.3 (thêm "đánh giá theo vai") | — |
| **2. Tổng quan nghiên cứu** | Như v2, sửa theo `docs/ra_soat_nguon.md` (EMP dạng KLR, Ostrensky & da Frota, L&V 2018) | v2 ch. 2 | — |
| **3. Dữ liệu** | | | 1.1, 2.3 |
| 3.1 Nguồn và phân loại dữ liệu | Định danh, thứ tự, tỉ lệ, thời gian, không gian; bảng biến | v2 3.1–3.2; trang 8; phụ lục A | 1.1 |
| 3.2 Quy trình từ dữ liệu thô đến sản phẩm | Tải về → làm sạch → căn độ trễ công bố → nhãn → không gian → Lift → app | trang 8, `item3_pipeline_light.jpg` | 1.1 |
| 3.3 Nhãn EMP | Dạng hai thành phần KLR, ngưỡng 3σ chính và 2σ độ nhạy, đối chiếu L&V, ca Chile 8/2007 | v2 3.4; `docs/case_doi_chieu_nhan_LV.md` | — |
| 3.4 Dữ liệu thiếu và cách xử lý | Heatmap có / thay thế / chưa công bố / thiếu; chỉ điền xuôi | trang 8, `item3_coverage_light.jpg` | 2.3 |
| 3.5 Chống rò rỉ tương lai | Bốn nguyên tắc; **[MỚI]** chế độ Blind Replay nay áp dụng ở Module 1, 2, 3 (trước chỉ Module 5) | v2 3.5; log 2026-12-08, 12-09 | — |
| **4. Người dùng và nhiệm vụ** | | | 1.2, 1.3 |
| 4.1 Hai user story | Nguyên văn; vai, cấp, việc cần làm | trang 10; `ROLE_SCENARIOS["…"]["job"]` | 1.2 |
| 4.2 Trừu tượng hóa nhiệm vụ | Khung Munzner | v2 4.1 | 1.3 |
| 4.3 Chọn nhóm biểu đồ cho từng story | Bảng câu hỏi → dữ liệu → nhóm biểu đồ → lý do | trang 10, `CHART_CHOICES` | 1.3 |
| 4.4 Wireframe | Hai wireframe, thứ tự đọc | `wireframe_us1.png`, `wireframe_us2.png` | 1.3 |
| **5. Thiết kế trực quan** | | | 1.3, 2.1 |
| 5.1 Năm module và liên kết | Module 1–5, liên kết chọn nước và khoảng thời gian, hai chế độ | v2 4.2–4.3 | — |
| 5.2 Công cụ cho từng vai **[MỚI]** | US1: danh sách theo dõi (Module 2). US2: kết cục của giai đoạn tương tự, ghi chú bằng chứng tải về (Blind Replay) | log 2026-12-08, 12-09 | 2.3 |
| 5.3 Thuộc tính tiền chú ý và Gestalt | Hai bảng, ảnh minh họa | trang 10, `item7_ex_*.png` | 1.3 |
| 5.4 Màu sắc | HSL, mù màu (Machado 2009), in trắng đen | v2 4.4; `palette_check.png` | 2.1 |
| 5.5 Tỷ lệ dữ liệu-mực và before/after | Các cặp trước/sau, bảng quyết định | v2 4.5; trang 7 | 2.1 |
| **6. Các loại dữ liệu đặc thù** | | | 2.2, 2.3 |
| 6.1 Chuỗi thời gian | Module 1, Module 4, đường Lift | `item1_m1_light.jpg`, `item1_m4_light.jpg` | 2.3 |
| 6.2 Dữ liệu không gian | Bản đồ ngoại tuyến, liên kết với heatmap | `item6_map_2008-10_light.jpg` | 2.3 |
| 6.3 Phân phối | EMP 12 nước, phân phối Lift | trang 9, `item4_*` | 2.2 |
| 6.4 Bất định | Forest plot, dải Lift qua k, cảnh báo ô ít đợt | trang 9, trang 3, `item5_*` | 2.2 |
| **7. Kết quả khám phá** | | | — |
| 7.1 Ngoại lực tích tụ trước các làn sóng | Fed 2017–18 so với 2022–23 | v2 5.1 | — |
| 7.2 Ai hứng đòn, qua kênh nào | Tháng 10/2008, tab VIX, tab dầu | v2 5.2 | — |
| 7.3 Bản đồ trạng thái và ablation | C − B, D − B, blind chứa 0; AUC 0,54 và 0,59 | v2 5.3–5.4 | — |
| 7.4 Dấu vân tay các làn sóng | 1997 và 2008; nặng so với chỉ vượt 2σ | v2 5.5 | — |
| 7.5 Độ nhạy | 2σ, quy tắc làn sóng theo lịch | v2 5.6 | — |
| **8. Đánh giá mức đáp ứng user story** | | | 2.3 |
| 8.1 Cách đánh giá | Theo vai: việc cần làm → các bước → đầu ra → không làm được → mức; thêm walkthrough và user study | **[MỚI]** trang 11 | 2.3 |
| 8.2 US1, giám đốc rủi ro | Kịch bản 2018-02 và 2022-03; mức: đủ ở nhận diện, một phần ở quyết định | **[MỚI]** trang 11 | 2.3 |
| 8.3 US2, chuyên viên | Kịch bản trên 5 nước của US1; mức: đủ ở so sánh, một phần ở "có căn cứ" | **[MỚI]** trang 11 | 2.3 |
| 8.4 Walkthrough | Walkthrough nhiệm vụ: 8 phát hiện, 3 đã sửa (nhiệm vụ hiện ra trước khi nhập mã; bài luyện tập; thanh bên gây nhầm). Đi theo vai: Module 1, 2, 3 lộ tương lai ở chế độ Blind, đã sửa | **[MỚI]** `docs/danh_gia_walkthrough.md`, log 2026-12-08 và 12-09 | 2.3 |
| 8.5 Mini user study (3 người, định tính) | Thiết kế 2 × 2 rút gọn (P1, P3, P5); kết quả **[CẦN ĐIỀN]** | v2 ch. 6 (sửa số người) | 2.3 |
| **9. Thảo luận, giới hạn, kết luận** | | | — |
| 9.1 Kiểm soát sai lệch | | v2 7.1 | — |
| 9.2 Bảy giới hạn đã chốt | Bảng 7 dòng, kèm ca Chile 8/2007 và lý do bỏ lãi suất khỏi EMP | v2 7.2 + kịch bản v2 mục 3 | — |
| 9.3 Kết luận và hướng tiếp | Mô tả, không dự báo; dự báo ngoài mẫu và baseline mạnh hơn là bước sau | v2 ch. 8 | — |
| **Tài liệu tham khảo** | Bổ sung theo `docs/ra_soat_nguon.md` | v2 | — |
| **Phụ lục** | A. Từ điển dữ liệu; B. Tham số config; C. Tài liệu user study (`user_study/materials/`); D. Bảng đối chiếu rubric | v2 phụ lục; `docs/rubric_mapping.md` | — |

**Chuyển từ v2 sang v3** (khi sửa tay file Word):
- v2 ch. 4 tách thành v3 ch. 4 (người dùng, wireframe), ch. 5 (thiết kế) và ch. 6 (loại dữ liệu).
- v2 ch. 5 thành v3 ch. 7.
- v2 ch. 6 thành v3 8.5, phần mới 8.1–8.4 đứng trước.
- v2 ch. 7 và 8 gộp thành v3 ch. 9.
- Phần dữ liệu thiếu (trước ở trang 8 và rải rác) có mục riêng 3.4.

## 4. Ảnh cần chụp mới

Chụp trên app bản mới nhất (sau `git pull`), theme sáng, 1600 × 1000 trở lên:

1. Module 2 ở chế độ Blind Replay, đứng ở 2018-02: tab Fed, bản đồ và danh sách theo dõi (slide 7, mục 5.2).
2. Blind Replay chế độ tự do, Argentina 2018-02, tab "Giai đoạn tương tự" có hai cột kết cục và nút ghi chú (slide 8, mục 5.2).
3. Như ảnh 2, với Thổ Nhĩ Kỳ 2018-02 (slide 8).
4. Trang 11, phần "Đứng ở vai giám đốc rủi ro" và "Đứng ở vai chuyên viên" (slide 9, mục 8.2–8.3).
5. Module 3 ở chế độ Blind Replay, Thổ Nhĩ Kỳ 2018-02: ô "Pha: Chưa biết kết quả" (mục 3.5).

## 5. Áp dụng

- **Slide:** sửa `scripts/make_slide_deck.py` theo bảng ở mục 2, kể cả ghi chú thuyết trình. Trước khi đăng lại, đọc deck đang đăng để giữ chỗ bạn đã điền tay.
- **Kịch bản bảo vệ v3:** viết theo đúng 14 slide, thay kịch bản v2. Có test kiểm số liệu như v2.
- **Báo cáo Word:** không ghi đè `docs/01_Bao_cao_do_an_v2.docx`. Hai cách:
  - (a) Bạn sắp lại file v2 bằng tay theo bảng ở mục 3.
  - (b) Mình tạo file mới `docs/01_Bao_cao_do_an_v3.docx` theo khung v3. Phần đã có lấy từ nội dung v2 trong script, phần mới viết thêm. Bạn chép những đoạn đã sửa tay từ v2 sang.
