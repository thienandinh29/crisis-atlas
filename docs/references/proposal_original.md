# CRISIS ATLAS

**Hình học của khủng hoảng: trực quan hóa ngoại lực và hành trình của các nền kinh tế trước khi sụp đổ**

Đề xuất đồ án môn Trực quan hóa dữ liệu · Dec 4, 2026 · @Anthien

## Tóm tắt

CRISIS ATLAS là một hệ thống trực quan tương tác cho thấy 12 nền kinh tế mới nổi đã di chuyển thế nào trong không gian kinh tế suốt 1995–2024, và ngoại lực toàn cầu đã đẩy chúng tới gần các đợt áp lực ngoại hối nghiêm trọng (khủng hoảng tiền tệ) ra sao. Thay vì 30 biểu đồ chuỗi thời gian rời rạc, mỗi nền kinh tế ở mỗi tháng là một điểm trên một bản đồ chung. Khủng hoảng hiện ra thành các vùng, các quỹ đạo và các dấu vân tay mà người xem nhìn là thấy.

**Câu hỏi trung tâm:** Trước khi sụp đổ, các nền kinh tế đã ở đâu, và ngoại lực đã đẩy chúng tới đó như thế nào?

1. **Ngoại lực:** Áp lực toàn cầu (lãi suất Fed, đồng USD, VIX, giá dầu, rủi ro địa chính trị) tích tụ thế nào trước mỗi làn sóng khủng hoảng, và nước nào chịu tác động nặng hơn vì phơi nhiễm cao hơn?
2. **Hình học:** Các trạng thái tiền khủng hoảng có tụ lại thành vùng riêng trong không gian kinh tế không, và các làn sóng khủng hoảng (1997, 2008, 2013, 2018, 2020, 2022) giống hay khác nhau?
3. **Diễn giải:** Bản đồ trạng thái kèm chế độ "phát lại mù" có giúp người xem nhận ra bất ổn nhanh và đúng hơn so với biểu đồ chuỗi thời gian thông thường không?

Đồ án là phần khám phá trực quan, chỉ mô tả. Phần dự báo ngoài mẫu (kNN, expanding window, PR-AUC) được để dành cho paper tiếp nối. Hệ thống có hai chế độ: Historical Atlas để phân tích hồi cứu trên toàn bộ lịch sử, và Blind Replay chỉ dùng thông tin có sẵn tại từng thời điểm.

## Định vị: điểm mới so với nghiên cứu trước

Bản đồ trạng thái ổn định tài chính, việc theo dõi quỹ đạo giữa các trạng thái và phân cụm tiền khủng hoảng đều đã có tiền lệ (Sarlin & Peltonen 2013; Göbel & Araújo 2020). Điểm mới của đồ án nằm ở cách kết hợp bốn thành phần dưới đây, không nằm ở từng thành phần riêng lẻ. Mức độ mới ở cấp công bố khoa học cần một tổng quan tài liệu có hệ thống để xác nhận.

| Khía cạnh | Nghiên cứu đã có | CRISIS ATLAS bổ sung |
| --- | --- | --- |
| Ngoại lực | Gộp chung với chỉ báo nội tại | Tách theo kênh truyền dẫn: mỗi lực toàn cầu nhân với đúng biến phơi nhiễm của nó |
| Bản đồ và quỹ đạo | SOM theo quý, 1990–2011, có theo dõi diễn biến từng nước | PCA theo tháng, kèm Neighborhood Lift đo một vùng nguy hiểm hơn tỷ lệ nền bao nhiêu lần |
| Đối tượng tương tự | Ô trên lưới SOM, hoặc cụm quốc gia | Giai đoạn lịch sử cụ thể, gọi tên được ("ví dụ: Thổ Nhĩ Kỳ 02/2018 gần với Indonesia 1997") |
| Kiểm chứng với con người | Không có | Blind Replay không rò rỉ tương lai + mini user study |

Đóng góp trực quan chính là **chế độ phát lại mù (Blind Replay)**: người xem đứng ở một tháng trong quá khứ, chỉ thấy dữ liệu đã có tại thời điểm đó, rồi tự phán đoán trước khi tương lai được mở ra. Cách này biến nguyên tắc "không nhìn trước tương lai" của nghiên cứu cảnh báo sớm thành trải nghiệm người xem cảm nhận được.

## Dữ liệu

Đơn vị quan sát là quốc gia–tháng: 12 nền kinh tế, dự kiến 1995–2024, tối đa khoảng 4.300 quan sát. Mốc bắt đầu chỉ được chốt sau khi kiểm tra độ phủ dữ liệu ở tuần 1. Mọi nguồn đều miễn phí và tải được bằng Python.

**Quốc gia:** Thái Lan, Indonesia, Hàn Quốc, Malaysia, Philippines, Ấn Độ, Brazil, Mexico, Argentina, Thổ Nhĩ Kỳ, Nam Phi, Chile. Việt Nam chỉ là case minh họa nếu không đủ dữ liệu dự trữ theo tháng. Danh sách sẽ chốt sau khi kiểm tra độ phủ dữ liệu ở tuần 1.

| Nhóm | Biến | Nguồn | Tần suất |
| --- | --- | --- | --- |
| G · Áp lực toàn cầu | Lãi suất Fed, VIX, giá dầu Brent | FRED | Tháng |
| G · Áp lực toàn cầu | Sức mạnh đồng USD: tỷ giá hiệu dụng danh nghĩa của Mỹ (chuỗi broad index cũ trên FRED đã ngừng, chuỗi mới chỉ có từ 2006) | BIS | Tháng |
| G · Áp lực toàn cầu | Geopolitical Risk Index, dùng chỉ số riêng từng nước | Caldara & Iacoviello | Tháng |
| B · Mức phơi nhiễm | Nợ nước ngoài ngắn hạn/dự trữ, nhập khẩu ròng nhiên liệu (có dấu), mức mở cửa tài khoản vốn Chinn–Ito | World Bank WDI, Chinn–Ito | Năm |
| V · Dễ tổn thương | Tăng trưởng tín dụng, lạm phát, cán cân vãng lai/GDP | WDI, IMF | Năm/quý |
| R · Chống chịu | Dự trữ ngoại hối (số tháng nhập khẩu), giá trị các tháng trước | WDI, IMF IFS | Năm/tháng |
| Nhãn | Tỷ giá so với USD, dự trữ ngoại hối | FRED, IMF IFS | Tháng |
| Đối chiếu | Ngày khủng hoảng ngân hàng, tiền tệ, nợ công | Laeven & Valencia (1970–2025) | Năm/tháng |

**Ma trận kênh truyền dẫn.** Mỗi lực toàn cầu chỉ được nhân với biến phơi nhiễm có cơ chế kinh tế rõ ràng, không nhân tất cả với nhau. Biến phơi nhiễm lấy giá trị đã công bố ở kỳ trước.

| Lực toàn cầu | Nhân với | Cơ chế |
| --- | --- | --- |
| Thay đổi lãi suất Fed | Nợ nước ngoài ngắn hạn/dự trữ | Fed tăng lãi suất thì chi phí tái cấp vốn bằng USD tăng |
| Δlog sức mạnh USD | Nợ nước ngoài ngắn hạn/dự trữ | USD mạnh lên làm khoản nợ ngoại tệ nặng hơn khi quy đổi |
| VIX | Mức mở cửa tài khoản vốn | Khi nhà đầu tư sợ rủi ro, vốn rút nhanh nhất khỏi nước mở cửa vốn |
| Δlog giá dầu | Nhập khẩu ròng nhiên liệu, có dấu | Nước nhập khẩu thâm hụt thêm; nước xuất khẩu tự nhận dấu ngược lại |
| Rủi ro địa chính trị | Không nhân | Dùng thẳng chỉ số GPR riêng của từng nước |

```latex
E^{oil}_{i,t} = \Delta\log(\mathrm{Oil}_t) \times \mathrm{NetFuelImports}_{i,t-1}
```

Đây là các chỉ báo áp lực theo giả thuyết, không phải hệ số tác động nhân quả. Cách biểu diễn này được so với các cách khác trong ablation ở mục Thiết kế, không mặc định là đúng.

**Nhãn sụp đổ: chỉ số áp lực ngoại hối (EMP).** Với mỗi nước, tính theo tháng:

```latex
\mathrm{EMP}_{t} = \frac{\Delta e_t}{e_{t-1}} - \frac{\sigma_e}{\sigma_r}\cdot\frac{\Delta r_t}{r_{t-1}}
```

Trong đó e là tỷ giá (nội tệ/USD), r là dự trữ ngoại hối, σ là độ lệch chuẩn tính trên giai đoạn hiệu chỉnh. Ngưỡng được định nghĩa từ đầu, không đổi theo số sự kiện thu được:

- **3σ (kịch bản chính):** áp lực ngoại hối nghiêm trọng.
- **2σ (phân tích độ nhạy):** áp lực ở mức thấp hơn, để xem kết luận có giữ nguyên không.

Các tháng vượt ngưỡng cách nhau dưới 6 tháng được gộp thành một đợt, tháng đầu tiên là thời điểm khởi phát. Danh sách Laeven & Valencia dùng để kiểm tra nhãn có hợp lý không, chứ không thay thế nhãn.

**Bốn nguyên tắc chống rò rỉ, áp dụng ngay cả khi chỉ vẽ:**

- Không dùng bất kỳ thông tin nào thuộc cửa sổ tương lai dùng để xác định nhãn. Tỷ giá và dự trữ của các tháng trước được phép dùng, nhưng phải kiểm tra độ nhạy khi bỏ chúng ra.
- Biến năm chỉ xuất hiện từ tháng được công bố, không nội suy ngược. Không có dữ liệu theo từng phiên bản công bố (vintage), nên Blind Replay được gọi đúng tên là pseudo-real-time.
- Chuẩn hóa và PCA của Blind Replay chỉ fit trên giai đoạn hiệu chỉnh (đến hết 2005) rồi đóng băng. Historical Atlas mới được fit trên toàn bộ lịch sử.
- Các tháng khủng hoảng và 6 tháng hậu khủng hoảng không được tính là "bình thường".

## Thiết kế trực quan: 5 module liên kết

Năm module chia sẻ một trục thời gian và một quốc gia đang chọn: kéo chọn một đoạn thời gian ở module 1 thì module 2 và 3 tô sáng đúng đoạn đó, bấm một quốc gia ở module 2 thì module 3 vẽ quỹ đạo của nước đó. Mỗi lựa chọn encoding được biện luận theo khung của Munzner (loại dữ liệu → nhiệm vụ → kênh thị giác).

| Module | Trả lời câu hỏi | Encoding | Vì sao chọn |
| --- | --- | --- | --- |
| 1. Global Force Spectrum | Ngoại lực tích tụ khi nào? | Heatmap: 5 hàng lực × 360 tháng, màu phân kỳ theo z-score; các làn sóng khủng hoảng là dải dọc | 5 đường line chồng lên nhau qua 360 tháng sẽ rối; heatmap cho thấy nhiều lực cùng "đỏ" một lúc chỉ trong một cái nhìn |
| 2. Exposure Matrix | Ai hứng đòn nặng nhất, qua kênh nào? | Heatmap 12 nước × tháng của ngoại lực hiệu dụng, một tab cho mỗi kênh trong ma trận truyền dẫn; dấu chấm đánh dấu tháng khởi phát | Cùng một cú sốc nhưng màu khác nhau theo hàng: hình ảnh trực tiếp của ý "ngoại lực là tương đối" |
| 3. Economic State Space | Trạng thái tiền khủng hoảng có tụ lại không? | PCA 2D với ba lớp chuyển đổi: điểm màu theo pha, mật độ dữ liệu, và Neighborhood Lift; kèm mũi tên loading và quỹ đạo có đuôi mờ dần | PCA làm chính vì trục giải thích được; lớp Lift tránh nhầm "đông điểm" với "nguy hiểm"; UMAP là tùy chọn |
| 4. Crisis Fingerprint | Các làn sóng giống hay khác nhau? | Small multiples theo thời gian sự kiện (từ −24 đến +12 tháng quanh khởi phát), mỗi làn sóng một ô, cùng thang đo | Cùng thang và cùng bố cục thì mắt so hình dạng ngay: 1997 tích tụ chậm, 2020 đổ ập xuống cùng lúc |
| 5. Blind Replay | Nếu đứng ở quá khứ, ta có nhận ra không? | Thanh trượt khóa tại một tháng từ 2006 trở đi; dữ liệu tương lai, nhãn chưa biết và dải sự kiện tương lai đều bị che; người xem đánh dấu "bất ổn / ổn" rồi bấm mở; bảng 5 giai đoạn tương tự chỉ lấy từ những giai đoạn đã biết kết quả | Đảo vai: người xem tự trải nghiệm thiên kiến nhìn lại và báo động giả, không chỉ đọc về chúng |

**Hai chế độ.** Historical Atlas fit chuẩn hóa và PCA trên toàn bộ lịch sử, phục vụ phân tích hồi cứu (kể cả 1997). Blind Replay dùng bản PCA fit trên dữ liệu đến hết 2005 rồi đóng băng, nên trục bản đồ không nhảy khi kéo thanh trượt mà vẫn không chứa thông tin tương lai.

**Neighborhood Lift.** Đo một vùng lân cận có tỷ lệ tiền khủng hoảng cao gấp bao nhiêu lần tỷ lệ nền của toàn mẫu:

```latex
L_h(x) = \frac{\frac{1}{k}\sum_{j \in N_k(x)} y_j^{(h)}}{\pi_h}
```

Với N\_k(x) là k láng giềng gần nhất, y = 1 nếu quan sát đó khởi phát khủng hoảng trong h tháng sau, π là tỷ lệ nền. Lift được tính trên không gian đặc trưng gốc, không trên bản chiếu 2D; loại láng giềng cùng nước ±12 tháng và cùng làn sóng; chỉ hiển thị khi đủ số láng giềng tối thiểu, kèm khoảng biến động qua nhiều giá trị k. Đây là số liệu mô tả trong mẫu, không phải điểm dự báo.

**Ablation: không gian nào lộ ra cấu trúc khủng hoảng?** Cùng tập quan sát, cùng quy tắc tìm láng giềng, mỗi nhóm biến được cân trọng số như nhau, so Lift trung bình của ba không gian:

| Không gian | Đặc trưng | Câu hỏi |
| --- | --- | --- |
| B | Nội tại (V, R) | Chỉ điểm yếu trong nước đã đủ chưa? |
| C | Ngoại lực hiệu dụng (theo ma trận kênh) | Ngoại lực qua mức phơi nhiễm nói được bao nhiêu? |
| D | C + B | Kết hợp có hơn B không? |

Không gian chỉ có G (lực toàn cầu thô) được báo cáo riêng: mọi nước cùng tháng có vector giống hệt nhau, nên nó chỉ nói về thời điểm, không so ngang được với B, C, D. Nếu D hơn B một cách ổn định qua nhiều làn sóng, đó là tín hiệu ban đầu cho giả thuyết ngoại lực có thêm thông tin, và là cầu nối sang paper.

Báo cáo thêm một mục **before / after**: một biểu đồ mặc định (12 đường tỷ giá chồng lên nhau) đặt cạnh module 2, giải thích từng quyết định thiết kế đã sửa gì. Màu: một bảng phân kỳ thân thiện người mù màu cho z-score, bốn màu phân loại cho bốn pha, dùng thống nhất ở mọi module.

## Mạch kể chuyện khi bảo vệ (10 phút)

Buổi bảo vệ mở bằng một câu đố, không mở bằng mục lục. Hội đồng được mời chơi thử trước, nghe giải thích sau.

1. **Câu đố (1 phút):** Mở Blind Replay ở Thổ Nhĩ Kỳ tháng 2/2018, dữ liệu tương lai bị che. Hỏi hội đồng: "Theo thầy cô, nước này ổn không?" rồi bấm mở.
2. **Ngoại lực (1,5 phút):** Module 1, lướt qua 30 năm, chỉ vào các cột "đỏ" trước mỗi làn sóng.
3. **Ai hứng đòn, qua kênh nào (1,5 phút):** Module 2, cùng một đợt Fed thắt chặt 2013 nhưng chỉ vài hàng bị nhuộm đậm; chuyển sang tab giá dầu để thấy nước xuất và nhập khẩu ngược màu nhau.
4. **Bản đồ (2 phút):** Module 3 trong Historical Atlas, chuyển từ lớp mật độ sang lớp Lift để chỉ ra vùng thật sự nguy hiểm, rồi cho xem kết quả ablation B/C/D.
5. **Dấu vân tay (1,5 phút):** Module 4, so 1997 với 2020, trả lời "khủng hoảng có giống nhau không".
6. **Bằng chứng (1,5 phút):** Kết quả mini user study: giao diện mới so với biểu đồ chuỗi thời gian.
7. **Giới hạn và hướng tiếp (1 phút):** Đây là mô tả, không phải dự báo; phần dự báo ngoài mẫu là paper tiếp nối.

Chuẩn bị sẵn một video quay màn hình 2 phút phòng trường hợp máy chiếu hoặc mạng trục trặc.

## Đánh giá: mini user study

8 người tham gia, mỗi người khoảng 20 phút, so sánh CRISIS ATLAS với một dashboard chuỗi thời gian thông thường trên cùng dữ liệu. Đây là phần biến đồ án từ "vẽ đẹp" thành "có bằng chứng".

- **Thiết kế:** Mỗi người dùng cả hai giao diện (within-subjects). Đảo cả thứ tự giao diện lẫn bộ tình huống theo sơ đồ 2 × 2, mỗi ô 2 người, để hiệu ứng học dần và độ khó của bộ tình huống không lẫn vào kết quả.
- **Công bằng giữa hai giao diện:** Cả hai dùng cùng biến, cùng giai đoạn, cùng quy tắc che dữ liệu tương lai; chỉ khác cách trình bày.
- **Nhiệm vụ:** Mỗi giao diện 4 tình huống dạng phát lại mù từ 2006 trở đi: "Nước X vào tháng Y có bị áp lực ngoại hối nghiêm trọng trong 12 tháng tới không?". Tên nước và năm được ẩn, tránh các cuộc khủng hoảng nổi tiếng mà người tham gia có thể đã biết kết quả. Mỗi bộ có cả ca khủng hoảng thật và ca báo động giả.
- **Đo lường:** Độ chính xác so với nhãn EMP, thời gian trả lời, độ tự tin (thang 1–5), và hai câu hỏi mở về điều giúp họ quyết định.
- **Cách báo cáo:** Với 8 người, chỉ báo cáo mô tả (trung bình, phân bố trên dot plot, trích ý kiến). Không tuyên bố "có ý nghĩa thống kê".

Kết quả nào cũng có giá trị: nếu giao diện mới không tốt hơn, phần thảo luận phân tích vì sao, và đó vẫn là một phát hiện trung thực.

## Kiểm soát sai lệch và giới hạn

Mỗi bẫy đều có một cách xử lý cụ thể và được nêu chủ động trong báo cáo, trước khi hội đồng hỏi.

| Bẫy | Xử lý |
| --- | --- |
| Blind Replay ngầm chứa tương lai qua chuẩn hóa và PCA | PCA và chuẩn hóa fit đến hết 2005 rồi đóng băng; chỉ phát lại từ 2006; che cả nhãn chưa biết, dải sự kiện tương lai và láng giềng chưa đủ thời gian quan sát kết quả |
| Thiên kiến nhìn lại: biết trước khủng hoảng nên gạch tăng nào cũng giống điềm báo | Vẽ cả báo động giả (vùng đỏ không dẫn tới khủng hoảng); Blind Replay để người xem tự thấy |
| Các nước cùng tháng dính vào nhau trên bản đồ | Loại láng giềng cùng nước ±12 tháng và cùng làn sóng; so các cách biểu diễn trong ablation thay vì mặc định G × B là đúng |
| Nhãn và đặc trưng trùng nhau | Không dùng thông tin trong cửa sổ tính nhãn; chạy lại khi bỏ biến tỷ giá và dự trữ để kiểm tra độ nhạy |
| Đổi ngưỡng để có đủ sự kiện | 3σ và 2σ định nghĩa từ đầu; 2σ chỉ dùng cho phân tích độ nhạy |
| "Đông điểm" bị hiểu nhầm là "nguy hiểm" | Dùng Neighborhood Lift so với tỷ lệ nền, không dùng mật độ thô |
| PCA bóp méo khoảng cách | Báo cáo tỷ lệ phương sai giữ lại; Lift và láng giềng tính trên không gian gốc, không trên bản chiếu 2D |
| Chuẩn hóa quyết định ai gần ai | Chuẩn hóa chung cho mọi nước; thêm nút xem bản chuẩn hóa theo từng nước để so sánh |

**Giới hạn nói thẳng:** Số đợt khủng hoảng độc lập ít và dồn cục theo làn sóng. Đồ án cho thấy đồng biến động và trình tự thời gian, không chứng minh quan hệ nhân quả và không tuyên bố khả năng dự báo.

## Kế hoạch 6 tuần và sản phẩm nộp

Làm trong 6 tuần, có ba cổng kiểm tra: không qua cổng thì kích hoạt phương án dự phòng ở mục Rủi ro thay vì đi tiếp.

&#91;embedded content: kế hoạch 6 tuần · 3 cổng kiểm tra\]

Tuần được tính từ lúc bắt đầu. Nếu hạn nộp gần hơn, gộp tuần 3 và 4, bỏ nút chuyển UMAP.

**Công cụ:** Python (pandas, scikit-learn) để xử lý; Plotly + Streamlit cho bản chắc chắn chạy được; nâng cấp module 1 và 5 lên Observable/D3 nếu còn thời gian, vì hai module này hưởng lợi nhiều nhất từ tương tác mượt.

**Sản phẩm nộp:** web app có link công khai; repo GitHub tái lập được (một lệnh tải dữ liệu, một lệnh dựng app); báo cáo; slide; video demo 2 phút.

## Rủi ro và phương án dự phòng

Rủi ro lớn nhất là dữ liệu, nên mọi phương án dự phòng đều giữ được 5 module, chỉ thu hẹp phạm vi.

| Rủi ro | Dấu hiệu nhận biết | Phương án dự phòng |
| --- | --- | --- |
| Thiếu dữ liệu theo tháng trước 2000 (dự trữ, tỷ giá hiệu dụng USD) | Kiểm tra độ phủ cuối tuần 1 | Lùi mốc về 2000; giữ 1997 là case riêng trong Historical Atlas, chỉ dùng tỷ giá |
| Ít đợt khủng hoảng với ngưỡng 3σ | Dưới khoảng 15 đợt | Giữ nguyên ngưỡng; thêm nước nếu dữ liệu cho phép, và nói rõ giới hạn về cỡ mẫu |
| Bản chiếu PCA 2D không tách được các pha | Các pha chồng lên nhau trên bản đồ | Không vội kết luận: xem Lift trên không gian gốc và các thành phần PCA bậc cao hơn, vì thông tin có thể nằm ở các chiều bị lược bỏ |
| Web app chậm hoặc lỗi khi demo | Không chạy kịp đến tuần 5 | Thu gọn về Streamlit + Plotly, Blind Replay dùng thanh trượt đơn giản; luôn có video dự phòng |
| Không tìm đủ 8 người cho user study | Cuối tuần 4 | 5 người vẫn đủ để tìm vấn đề khả dụng; báo cáo là đánh giá định tính |

## Tài liệu tham khảo

1. Sarlin, P., & Peltonen, T. A. (2013). [Mapping the state of financial stability](https://econpapers.repec.org/RePEc:eee:intfin:v:26:y:2013:i:c:p:46-76). *Journal of International Financial Markets, Institutions and Money*, 26, 46–76.
2. Araújo, T., & Louçã, F. (2007). The geometry of crashes: A measure of the dynamics of stock market crises. *Quantitative Finance*, 7(1), 63–74.
3. Göbel, M., & Araújo, T. (2020). [Indicators of economic crises: A data-driven clustering approach](https://doi.org/10.1007/s41109-020-00280-4). *Applied Network Science*, 5, 44.
4. Kaminsky, G., Lizondo, S., & Reinhart, C. M. (1998). Leading indicators of currency crises. *IMF Staff Papers*, 45(1), 1–48.
5. Eichengreen, B., Rose, A. K., & Wyplosz, C. (1996). Contagious currency crises. NBER Working Paper 5681.
6. Bussière, M., & Fratzscher, M. (2006). Towards a new early warning system of financial crises. *Journal of International Money and Finance*, 25(6), 953–973.
7. Boonman, T. M., Jacobs, J. P. A. M., Kuper, G. H., & Romero, A. (2019). [Early warning systems for currency crises with real-time data](https://link.springer.com/content/pdf/10.1007/s11079-019-09530-0.pdf). *Open Economies Review*, 30(4), 813–835.
8. Rey, H. (2015). Dilemma not trilemma: The global financial cycle and monetary policy independence. NBER Working Paper 21162.
9. Ostrensky, V. P., & Frota, L. M. (2023). [Early warning systems via machine learning: A study of currency crises](https://doi.org/10.11606/1980-5330/ea189768). *Economia Aplicada*. (Tên tác giả cần đối chiếu lại với bản PDF.)
10. Laeven, L., & Valencia, F. (2026). [Systemic banking crises database: 1970–2025](https://ideas.repec.org/p/imf/imfwpa/2026-094.html). IMF Working Paper 2026/094.
11. Caldara, D., & Iacoviello, M. (2022). [Measuring geopolitical risk](https://www.matteoiacoviello.com/gpr.htm). *American Economic Review*, 112(4), 1194–1225.
12. Munzner, T. (2014). *Visualization Analysis and Design*. CRC Press.
