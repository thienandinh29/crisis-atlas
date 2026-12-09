# Kết quả mini user study (3 người, 2026-12-09)

Ba người tham gia: P1, P3, P5, theo `user_study/materials/checklist_dieu_phoi.md`. Theo người điều phối, người tham gia **không chuyên** về kinh tế vĩ mô hay tài chính. Đây khác với hai vai trong user story (giám đốc rủi ro, chuyên viên), nên kết quả nói về mức **người không chuyên đọc được giao diện**. Chỉ mô tả, không kiểm định.

Nhật ký gốc: `user_study/responses/P1.csv`, `P3.csv`, `P5.csv` (ngoài git). Bảng dưới tính bằng đúng hàm của trang 11 (`study.load_responses`, `study.summarize_responses`); US1 được chấm lại từ file đáp án.

## 1. Sơ đồ đã chạy

| Người | Phần 1 | Phần 2 | Ghi chú |
| --- | --- | --- | --- |
| P1 | ATLAS, bộ S1 | Baseline, bộ S2 | Lệch quy trình: làm US2 ở cả hai giao diện trước rồi mới làm US1, nên US1 ở ATLAS làm sau cùng. App chạy nhầm thư mục không có file đáp án nên log ghi US1 bằng 0; đã chấm lại từ đáp án. |
| P3 | ATLAS, bộ S2 | Baseline, bộ S1 | Đúng quy trình. |
| P5 | Baseline, bộ S1 | ATLAS, bộ S2 | Đúng quy trình. |

Với 3 người, ATLAS gặp bộ S2 hai lần và bộ S1 một lần. Cách xử lý đã chốt trước khi chạy P5: giữ kế hoạch, tách kết quả US2 theo bộ.

## 2. Kết quả định lượng

| Nhiệm vụ | Chỉ số | CRISIS ATLAS | Baseline |
| --- | --- | --- | --- |
| US1 (3 nước chịu ngoại lực lớn nhất) | số nước đúng TB / 3 | **2,83** (6 nhiệm vụ) | 2,00 (6 nhiệm vụ) |
| US1 | thời gian trung vị | **20 giây** | 27 giây |
| US2 (bất ổn trong 12 tháng tới?) | tỷ lệ đúng | 0,33 (4/12) | **0,75** (9/12) |
| US2 | thời gian trung vị | 37 giây | 36 giây |
| US2 | bỏ sót / báo động giả | 4 / 4 | 2 / 1 |
| Cả hai | độ tự tin TB (1–5) | US1 3,3 · US2 2,9 | US1 3,5 · US2 3,2 |

**US2 tách theo bộ câu hỏi:**

| Bộ | CRISIS ATLAS | Baseline |
| --- | --- | --- |
| S1 (C1–C4) | 0,75 (3/4, một người) | 1,00 (8/8, hai người) |
| S2 (C5–C8) | 0,12 (1/8, hai người) | 0,25 (1/4, một người) |

- Bộ S2 khó hơn hẳn bộ S1 ở cả hai giao diện (2/12 so với 11/12). Phần lớn chênh lệch US2 giữa hai giao diện đến từ việc ATLAS gặp bộ S2 nhiều hơn.
- Trong từng bộ, baseline vẫn bằng hoặc cao hơn ATLAS. Vì vậy **không có dấu hiệu ATLAS giúp người không chuyên phán đoán US2 tốt hơn.**
- Theo ca: C5 (Ấn Độ 3/2011, có khủng hoảng) bị cả 3 người bỏ sót; C8 (Argentina 1/2006, báo động giả) bị cả 3 người báo bất ổn. C3 (Chile 2/2007) bị một người bỏ sót. Nhãn của C3 đến từ đợt Chile 8/2007 do ngân hàng thương mại rút tiền gửi đô la, không phải áp lực lên đồng peso (docs/case_doi_chieu_nhan_LV.md), nên bỏ sót ở ca này hợp lý về kinh tế.

## 3. Phát hiện định tính (người điều phối tổng hợp)

1. **US1 dễ ở cả hai giao diện:** người tham gia chỉ cần nhìn ô nào đỏ hoặc cao nhất rồi chọn. ATLAS nhanh và chính xác hơn vì đọc một cột tô sáng và bản đồ dễ hơn dò 12 đường chồng nhau.
2. **US2 khó hơn hẳn;** trang baseline có quá nhiều chỉ số, và người tham gia không biết các chỉ số đó là gì nên khó phán đoán.
3. **Giai đoạn tương tự không giúp:** các nước "gần nhau" không liên quan đến nhau; cả 5 giai đoạn gần nhất đều "không" mà nước đó vẫn khủng hoảng. Người tham gia tự nhận ra đúng kết quả chính của đồ án: căn cứ lịch sử yếu (Lift tháng tiền khủng hoảng gần như bằng tháng bình thường; ca Thổ Nhĩ Kỳ 2/2018 trong kịch bản US2).
4. **Bản đồ trạng thái (PCA) khó nhìn, ít thông tin.** Điều này khớp với số đo: bản chiếu 2D chỉ giữ khoảng một phần ba phương sai và tháng tiền khủng hoảng chồng lên tháng bình thường.
5. **Biểu đồ chuỗi thời gian nên ghi rõ tăng là hại hay lợi** (ví dụ dự trữ giảm là xấu, tỷ giá tăng tức mất giá là xấu).
6. **(P5) Cú sốc ập đến bất ngờ:** có những đợt khủng hoảng lớn xuất hiện khi các đường chưa có dấu hiệu tăng đáng kể. Trạng thái của một nền kinh tế có thể đổi rất nhanh. Điều này khớp với Module 4: làn sóng 2020 ập đến cùng cú sốc, không có tích tụ trước đó.

## 4. Đọc kết quả theo user story

- **US1 (giám đốc rủi ro):** giao diện đáp ứng tốt việc **đọc ra đúng và nhanh** nước nào chịu ngoại lực lớn nhất, kể cả với người không chuyên.
- **US2 (chuyên viên):** người không chuyên không phán đoán tốt hơn với ATLAS. Hai tab "Bản đồ trạng thái" và "Giai đoạn tương tự" chưa giúp họ ra quyết định. Họ đọc **đúng** thông điệp rằng căn cứ lịch sử yếu và khủng hoảng có thể ập đến không báo trước. Giao diện không tạo cảm giác chắc chắn giả; nhưng nó cũng không cho người không chuyên một cách đọc thay thế.
- Mức đáp ứng trên trang 11:
  - US1, "đọc ra đúng và nhanh": **Đủ**.
  - US2, "phán đoán bất ổn đúng hơn": **Không đạt với người không chuyên**, chưa thử với chuyên gia.

## 5. Giới hạn của study

- 3 người, không chuyên, không phải chuyên gia như hai vai; chỉ mô tả.
- Bộ câu hỏi không cân bằng giữa hai giao diện (mục 1).
- P1 lệch quy trình.
- Người điều phối là người làm đồ án.

## 6. Cải tiến rút ra (làm sau study, nêu rõ trong báo cáo là sau study)

1. **Đã làm (2026-12-09, sau khi chạy xong cả ba người):** nhãn chiều "↑ xấu" / "↓ xấu" / "tùy nước" trên tiêu đề từng biểu đồ chuỗi thời gian ở trang Baseline và tab Chuỗi thời gian của Blind Replay, kèm bảng "Các chỉ số nghĩa là gì?" giải thích bằng lời thường. Hai trang dùng chung một bảng (`src/crisis_atlas/viz/plain.py`). Chưa kiểm chứng lại với người dùng.
2. Chế độ "đọc nhanh" cho người không chuyên: chỉ 3–4 tín hiệu chính kèm chú giải bằng lời thường (ý 2, 4).
3. Ở tab "Giai đoạn tương tự", nói thẳng khi căn cứ yếu, ví dụ "cả 5 giai đoạn đều không có khủng hoảng, nhưng trên toàn mẫu điều này không loại trừ khủng hoảng" (ý 3, 6).
