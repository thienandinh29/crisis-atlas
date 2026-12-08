# Kịch bản bảo vệ v2 (10 phút) — bản nháp khớp với kết quả đã chốt

Bản này thay cho các câu đã lỗi thời trong `docs/04_Kich_ban_bao_ve.docx` (file Word đó không bị sửa). Ba chỗ đã đổi so với bản Word, vì số liệu hiện tại không ủng hộ:

| Bản Word nói | Số liệu hiện tại | Bản này làm gì |
| --- | --- | --- |
| "Fed thắt chặt 2013: chỉ vài hàng đậm" | Chuỗi lãi suất Fed phẳng năm 2013 (thay đổi theo tháng trong ±0,04 điểm) | Kể đợt 2017–18 làm câu chuyện chính (Argentina và Thổ Nhĩ Kỳ), đợt 2022–23 làm đối chiếu (chốt 2026-12-06) |
| Lớp Lift cho thấy "vùng thật sự nguy hiểm" | AUC mô tả của Lift ở không gian D chỉ 0,54 (historical) và 0,59 (blind); tháng tiền khủng hoảng chồng lên tháng bình thường | Nói thẳng: không có vùng tách bạch; giá trị của bản đồ là quỹ đạo và giai đoạn tương tự |
| "So 1997 với 2020: tích tụ chậm và đổ ập" | Panel 2020 chỉ có 1 đợt; mẫu hình này không hiện rõ trong áp lực ngoại lực hiệu dụng | So 1997 (6 đợt) với 2008 (7 đợt), hai làn sóng đủ đợt; cảnh báo các ô 1–2 đợt |

Mọi con số trong file này khớp với `reports/` (test `tests/test_defense_v2.py` kiểm). Chữ **[CẦN ĐIỀN]** là chỗ chỉ bạn điền được.

## 1. Dòng thời gian

| # | Phần | Thời gian | Màn hình | Làm gì |
| --- | --- | --- | --- | --- |
| 1 | Câu đố | 1' | Blind Replay (US2) | Thổ Nhĩ Kỳ tháng 02/2018, tương lai bị che; hội đồng đoán, rồi bấm mở |
| 2 | Ngoại lực Fed | 2' | Module 1, rồi Module 2 tab Fed | 2017–18: lực nhỏ, Argentina và Thổ Nhĩ Kỳ đậm nhất, cùng khởi phát 8/2018; 2022–23 đối chiếu |
| 3 | Ai hứng đòn | 1'30 | Module 2 và bản đồ | Tháng 10/2008: 6 nước khởi phát; tab VIX; tab giá dầu ngược màu |
| 4 | Bản đồ và bằng chứng | 2' | Module 3, forest plot | Bản đồ 2D chỉ là cái nhìn một phần; ablation: C − B có, D tự nó không, blind chưa |
| 5 | Dấu vân tay | 1' | Module 4 | 1997 và 2008, hai làn sóng đủ đợt |
| 6 | Bằng chứng từ người dùng | 1'30 | Slide | Kết quả mini user study **[CẦN ĐIỀN]** |
| 7 | Giới hạn | 1' | Slide | Mô tả, không dự báo; việc tiếp theo |

Tổng 10'. Chuẩn bị video quay màn hình 2 phút phòng khi máy chiếu hoặc mạng lỗi.

## 2. Lời thoại gợi ý

Đọc to, bấm giờ, sửa cho đúng giọng của bạn.

### 1. Câu đố (1')

"Trước khi tôi giải thích gì, mời thầy cô chơi thử. Đây là một nước, một tháng, và mọi dữ liệu sau tháng này đã bị che. Câu hỏi: trong 12 tháng tới nước này có chịu áp lực ngoại hối nghiêm trọng không? (đợi hội đồng trả lời, hỏi mức tự tin) Tôi mở kết quả." Bấm mở. Sau đó: "Cách này buộc ta nhìn như người ở thời điểm đó, không như người đã biết kết cục."

### 2. Ngoại lực Fed (2')

"Đây là năm lực toàn cầu trong 30 năm: lãi suất Fed, đồng USD, VIX, giá dầu, rủi ro địa chính trị, vẽ theo z-score của thay đổi 12 tháng. Lấy lãi suất Fed. Từ 6/2017 đến 8/2018, Fed chỉ nâng lãi suất từ 1,04% lên 1,91%. Trên Module 1 dải này rất nhạt, z cao nhất khoảng 0,68, trong khi đợt 2022–23 lên tới 3,03."

Chuyển sang Module 2, tab Fed × nợ ngắn hạn/dự trữ, khoảng 2017-06 → 2018-12.

"Lực nhỏ, nhưng không chia đều. Ở mọi tháng Fed tăng lãi suất trong giai đoạn này, hai hàng đậm nhất là Argentina và Thổ Nhĩ Kỳ, hai nước có nợ ngắn hạn so với dự trữ cao nhất: trung bình 157% và 89%, so với 15% của Brazil. Tháng 8/2018, cả hai cùng khởi phát một đợt áp lực ngoại hối 3σ. Nam Phi, đứng thứ ba, vượt ngưỡng 2σ cùng tháng. Hàn Quốc, Philippines và Brazil ở cuối bảng và không có đợt nào. Thổ Nhĩ Kỳ cũng chính là câu đố lúc nãy."

"Để đối chiếu, năm 2022–23 Fed nâng lãi suất từ 0,20% lên 5,12%, mạnh nhất trong 30 năm. Thứ tự phơi nhiễm gần như giữ nguyên: Thổ Nhĩ Kỳ, Argentina, Nam Phi, Chile. Nhưng ở ngưỡng 3σ chỉ có Chile (6/2022) và Argentina (12/2023, trùng đợt phá giá trong nước sau bầu cử) khởi phát. Lực lớn không tự kéo theo đổ vỡ. Tôi trình bày đây là trùng khớp mô tả, không phải quan hệ nhân quả: năm 2018 cả hai nước còn có vấn đề trong nước. Tôi cũng không dùng ví dụ Fed 2013, vì chuỗi lãi suất Fed phẳng năm đó; cú sốc 2013 nằm ở lợi suất dài hạn nên không thuộc lực này."

### 3. Ai hứng đòn, qua kênh nào (1'30)

"Cùng một cú sốc toàn cầu không đập đều lên mọi nước. Mỗi lực chỉ nhân với một biến phơi nhiễm; ở tab VIX thì nhân với độ mở cửa vốn. Tháng 10/2008: bản đồ đánh dấu đúng 6 nước khởi phát trong tháng. Chuyển sang tab giá dầu: nước nhập khẩu và nước xuất khẩu nhiên liệu ngược màu nhau." Bấm một nước trên bản đồ để hàng của nó sáng lên ở heatmap.

### 4. Bản đồ và bằng chứng (2')

"Mỗi nước ở mỗi tháng là một điểm. Bản đồ 2D giữ 34,6% phương sai và có độ tin cậy 0,79. Tháng tiền khủng hoảng chồng lên tháng bình thường. Khi dùng toàn lịch sử, Neighborhood Lift cho chênh lệch C − B là +0,41, với khoảng bootstrap theo cụm đợt từ +0,07 đến +0,74. Khoảng theo cụm làn sóng cũng nằm trên 0. D − B có cận dưới +0,0252 theo cụm đợt và +0,0047 theo cụm làn sóng. Hiệu Lift của D chỉ +0,01 và hiệu của B là −0,26. Ở chế độ blind, các khoảng trong hình đều chứa 0." Chỉ vào forest plot.

### 5. Dấu vân tay (1')

"Mỗi ô là một làn sóng, cùng thang đo, từ 24 tháng trước đến 12 tháng sau khởi phát. 1997 có 6 đợt và 2008 có 7 đợt nên đường trung bình có ý nghĩa mô tả. Các ô 2013, 2018, 2020, 2022 chỉ có 1 đến 2 đợt; app cảnh báo điều đó, và tôi không rút ra mẫu hình từ chúng."

### 6. Bằng chứng từ người dùng (1'30)

**[CẦN ĐIỀN]** Nêu: 8 người, hai giao diện, hai loại nhiệm vụ (US2 phán đoán Blind Replay, US1 "3 nước chịu ngoại lực lớn nhất"); độ chính xác, thời gian, độ tự tin; một hai ý kiến trích. "Với 8 người tôi chỉ mô tả, không tuyên bố ý nghĩa thống kê." Nếu giao diện mới không hơn: nói thẳng và nêu lý do.

### 7. Giới hạn và hướng tiếp (1')

"Đây là mô tả, không phải dự báo. Hạn chế chính: chỉ 32 đợt 3σ, dồn ở 1997 và 2008, và 14 đợt nằm ngoài mọi làn sóng đã định nghĩa; đối chiếu nhãn với Laeven và Valencia 2018 chỉ ở mức mô tả (theo năm, đến 2017; Ấn Độ và Chile có nhiều đợt EMP mà L&V không ghi khủng hoảng nào); Blind Replay là giả thời gian thực vì không có dữ liệu theo phiên bản công bố. Có bảy hướng tôi cố ý không làm thêm để không đổi kết quả sau khi đã xem số liệu; chúng nằm trong phần hạn chế của báo cáo. Bước tiếp theo là dự báo ngoài mẫu và một baseline mạnh hơn."

## 3. Hạn chế đã chốt: không làm thêm (quyết định 2026-12-06)

Bảy hướng dưới đây được cân nhắc rồi để lại, vì làm lúc này nghĩa là đổi định nghĩa hoặc kết quả sau khi đã xem số liệu. Dùng bảng này cho slide giới hạn và khi hội đồng hỏi "sao không thử ...".

| Hướng chưa làm | Hạn chế nó để lại | Vì sao không làm bây giờ |
| --- | --- | --- |
| Ngưỡng σ gộp cho mọi nước | Ngưỡng tính riêng từng nước nên độ nhạy khác nhau (ngưỡng 3σ của Ấn Độ 0,063 so với Indonesia 0,529) | Ngưỡng được chốt từ đầu; đổi sau khi thấy kết quả là chỉnh hậu kiểm |
| Nhãn phụ theo mất giá cộng dồn 12 tháng | Nhãn theo tháng bỏ sót mất giá dàn trải trong năm (Brazil 2015, Nam Phi 2015, Argentina 2013, Thổ Nhĩ Kỳ 1996) | Là một định nghĩa nhãn thứ hai, cần chạy lại toàn bộ phân tích |
| Mở rộng danh sách làn sóng | 14/32 đợt 3σ nằm ngoài mọi làn sóng đã định nghĩa | Quy tắc loại láng giềng cùng làn sóng dùng danh sách này, đổi danh sách sẽ đổi Lift và ablation |
| Baseline mạnh hơn (xem chuỗi nước khác, ẩn danh) | Baseline chỉ có chuỗi của nước đang xem; ATLAS có bảng giai đoạn tương tự từ nước khác | Đổi thiết kế user study khi chưa chạy thử; nêu như một giới hạn của phép so |
| Ablation có và không có biến nợ ngắn hạn | Proxy nợ ngắn hạn yếu ở Argentina, Thái Lan, Nam Phi, và đây là biến phơi nhiễm của kênh Fed | Thêm một biến thể ablation sau khi đã xem kết quả chính |
| Lợi suất 10 năm cho lực Fed | Lực Fed là lãi suất ngắn hạn nên không thấy cú sốc taper tantrum 2013 | Đổi định nghĩa lực; câu chuyện Fed dùng 2017–18 và 2022–23 thay thế |
| Loại biến động định giá và giao dịch chính thức khỏi dự trữ | Dự trữ (IMF, không gồm vàng, tính bằng USD) còn đổi theo tỷ giá của phần dự trữ không phải USD và theo giao dịch chính thức, nên phần dự trữ của EMP có nhiễu: 7/32 đợt 3σ có phần dự trữ lớn hơn phần tỷ giá lúc khởi phát (ví dụ Chile 8/2007) | Đổi định nghĩa nhãn EMP sau khi đã xem kết quả |

## 4. Câu hỏi hội đồng dự kiến

| Câu hỏi | Trả lời ngắn |
| --- | --- |
| Blind Replay có thật sự không nhìn trước tương lai? | Chuẩn hóa và PCA fit đến 2005 rồi đóng băng; che nhãn, sự kiện và láng giềng chưa đủ thời gian quan sát; biến năm chỉ có từ tháng công bố. Gọi đúng tên là giả thời gian thực, vì không có dữ liệu theo phiên bản công bố. |
| Biết trước khủng hoảng thì gạch nào cũng giống điềm báo? | Vẽ cả báo động giả (ca không khủng hoảng nhưng căng thẳng cao); Blind Replay để người xem tự trải nghiệm. |
| Kết quả ablation yếu, vậy đồ án có giá trị gì? | Giá trị là công cụ nhìn quỹ đạo, ngoại lực theo kênh và giai đoạn tương tự, cùng một kết quả trung thực: ngoại lực tách tốt hơn nội tại ở historical, nhưng không có vùng tiền khủng hoảng tách bạch và blind chưa có tín hiệu đáng tin. |
| D (kết hợp) không tốt hơn C, sao còn nêu? | Hiệu Lift của D là +0,01 và của B là −0,26. D − B có hai cận dưới dương, trong đó cận theo cụm làn sóng chỉ +0,0047. Hai khoảng của D − C đều chứa 0. |
| Vì sao không dùng ví dụ Fed 2013? | Chuỗi lãi suất Fed phẳng năm 2013; taper tantrum là lợi suất dài hạn. Đổi định nghĩa lực là quyết định riêng nên tôi để ngoài, và dùng 2017–18 thay thế. |
| Argentina và Thổ Nhĩ Kỳ 2018 là do Fed hay do chuyện trong nước? | App không tách được, và tôi không tuyên bố nhân quả. Điều app cho thấy: cùng một lực nhỏ, hai nước phơi nhiễm cao nhất là hai nước khởi phát. Năm 2022–23 lực lớn gấp nhiều lần nhưng ở 3σ chỉ hai đợt, nên phơi nhiễm cao không đồng nghĩa với đổ vỡ. |
| Biến nợ ngắn hạn/dự trữ của Argentina có đáng tin? | Đây là điểm yếu đã ghi: proxy nợ ngắn hạn yếu ở Argentina, Thái Lan và Nam Phi. Thứ hạng 2018 vẫn giữ nếu bỏ Argentina: Thổ Nhĩ Kỳ đứng đầu các nước còn lại. |
| Các nước cùng tháng có dính vào nhau? | Loại láng giềng cùng nước ±12 tháng và cùng làn sóng; quy tắc làn sóng theo khởi phát kế tiếp là chính, theo lịch là độ nhạy, kết quả báo cả hai. |
| Nhãn có trùng với đặc trưng? | Không dùng thông tin trong cửa sổ nhãn; chạy lại khi bỏ tỷ giá và dự trữ theo tháng. |
| Có đổi ngưỡng để có thêm sự kiện? | 3σ và 2σ định nghĩa từ đầu; 2σ chỉ để độ nhạy. |
| Vì sao EMP không có lãi suất như chỉ số của Eichengreen, Rose và Wyplosz? | Đồ án dùng dạng hai thành phần của Kaminsky, Lizondo và Reinhart (1998): tỷ giá và dự trữ, có trọng số theo tỷ lệ độ lệch chuẩn. Công thức này chốt từ đề xuất, trước khi xem dữ liệu. Theo cách làm phổ biến từ KLR, lãi suất bị bỏ vì ở các nước mới nổi, lãi suất thị trường theo tháng thường thiếu hoặc bị điều tiết hành chính. Thêm lãi suất vào là một phép kiểm độ nhạy mới, nên tôi để ở phần hạn chế và không chạy thêm sau khi đã xem kết quả. |
| 14/32 đợt ngoài làn sóng thì sao? | Đã nêu là giới hạn; danh sách làn sóng có thể bổ sung nhưng sẽ đổi kết quả nên là bước sau. |
| Đã đối chiếu với Laeven và Valencia chưa? | Có, ở mức mô tả, với bản 2018 (khủng hoảng **tiền tệ** theo năm, đến 2017; cửa sổ ±1 năm đặt trước khi ghép). 9/13 khủng hoảng tiền tệ của 12 nước có đợt EMP 3σ gần (11/13 nếu tính 2σ); Brazil 2015 và Nam Phi 2015 không có đợt EMP ở cả hai ngưỡng. Ngược lại chỉ 8/24 đợt EMP 3σ đến 2017 có khủng hoảng L&V gần, và 9/16 đợt không khớp thuộc Ấn Độ và Chile, hai nước L&V không ghi khủng hoảng tiền tệ nào. Hai bên khác định nghĩa (L&V: mất giá theo năm; EMP: theo tháng, ngưỡng riêng từng nước, có dự trữ) nên L&V không phải đáp án. Bản 2026 chỉ có khủng hoảng ngân hàng: 9/10 khủng hoảng ngân hàng có đợt EMP 3σ gần, và 7/32 đợt EMP 3σ có khủng hoảng ngân hàng đi kèm. Đối chiếu tạm với 24 sự kiện nổi tiếng viết tay: khớp 18/24 ở 3σ và 20/24 ở 2σ. |
| Nhãn lệch với L&V như vậy, nhãn có đáng tin không? | Tôi dùng biểu đồ để tìm vì sao lệch (trang "Đối chiếu nhãn"): bốn kiểu lệch đều do định nghĩa, không thấy lỗi tính. L&V có mà EMP không: mất giá dàn trải trong năm, không tháng nào vượt ngưỡng (Brazil 2015: tỷ giá tăng 68% nhưng EMP cao nhất 0,49 ngưỡng). EMP có mà L&V không: ngưỡng riêng của nước ít biến động rất nhỏ (Ấn Độ 0,063 so với Indonesia 0,529), hoặc do dự trữ chứ không do tỷ giá (Chile 8/2007: dự trữ giảm 15% trong một tháng. Theo bản tin tháng 11/2007 của Ngân hàng Trung ương Chile, gần như toàn bộ là do ngân hàng thương mại rút tiền gửi đô la khỏi Ngân hàng Trung ương; Ngân hàng Trung ương không bán ngoại tệ). Nhãn chốt từ đầu nên tôi không chỉnh theo L&V; tôi nêu các điểm này là giới hạn. |
| Đông điểm có phải nguy hiểm? | Không: dùng Neighborhood Lift so với tỷ lệ nền, và kết quả cho thấy vùng nguy hiểm không tách bạch. |
| PCA có bóp méo khoảng cách? | Có: bản đồ giữ 34,6% phương sai; Lift tính trên không gian gốc, và độ tin cậy 0,79 luôn hiển thị. |
| Baseline có công bằng không? | Cùng biến, cùng giai đoạn, cùng che tương lai. Nhưng bảng giai đoạn tương tự của ATLAS dùng lịch sử nước khác, baseline thì không: đó là một phần của điều được so, và tôi nêu nó như một giới hạn. |
| 8 người có đủ kết luận? | Không tuyên bố ý nghĩa thống kê; chỉ mô tả và trích ý kiến. |
| Điểm mới so với Sarlin và Peltonen? | Kết hợp bốn thành phần: kênh truyền dẫn, PCA tháng + Lift, giai đoạn gọi tên được, Blind Replay + user study. Mức mới ở cấp công bố cần tổng quan hệ thống mới xác nhận. |

## 5. Checklist trước buổi bảo vệ

- [ ] App công khai chạy được trên mạng của phòng bảo vệ (quyết định chỗ host trước; `data/` không có trong git).
- [ ] Bản chạy local đã mở sẵn phòng khi mạng lỗi (`uv run streamlit run app/Home.py`).
- [ ] Video demo 2 phút có trên máy và USB.
- [ ] Blind Replay đã đặt sẵn Thổ Nhĩ Kỳ tháng 02/2018 (không phải ca của user study).
- [ ] Module 2 đã đặt sẵn khoảng 2017-06 → 2018-12 và tab Fed; biết chỗ đổi sang 2022-03 → 2023-12 để đối chiếu.
- [ ] Slide xuất PDF dự phòng.
- [ ] Đã tập trọn 10 phút ít nhất 3 lần, có bấm giờ.
- [ ] Nhớ rằng file đáp án (`cases_key.csv`, `us1_tasks_key.csv`) không có trên máy khác; trên máy bảo vệ chỉ demo, đừng chạy chế độ study.
- [ ] Repo đang riêng tư: chuyển về công khai chỉ sau khi chạy xong user study, nếu hội đồng cần link.
