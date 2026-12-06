# Bảng đối chiếu rubric ↔ sản phẩm

Mỗi mục rubric trỏ tới trang hoặc biểu đồ đáp ứng, ảnh chụp (đường dẫn tính từ thư mục gốc repo; ảnh ở `reports/figures/`) và commit. Phần phân tích (nhãn EMP, σ, panel, Lift, ablation, quy tắc láng giềng, các ca user study) không bị thay đổi trong đợt bổ sung này; xem `log.md` để biết kiểm tra từng bước.

Tên trang là tên file trong `app/pages/`. Mọi trang đã mở trên trình duyệt ở cả theme sáng và tối (ảnh `_light` và `_dark`), trừ chỗ ghi khác ở cột "Ghi chú".

## Giữa kỳ

| Mục | Yêu cầu | Trang hoặc biểu đồ | Ảnh chụp | Commit |
| --- | --- | --- | --- | --- |
| 1.1 | Bối cảnh | Trang chủ `app/Home.py`; chương 1 báo cáo | — | trước đợt rubric |
| 1.1 | Phân loại dữ liệu (định danh, thứ tự, tỉ lệ, thời gian, không gian) | Trang 8 "Dữ liệu và dữ liệu thiếu", mục bảng phân loại biến (tên, nhóm G/B/V/R/nhãn, kiểu dữ liệu, nguồn, tần suất, đơn vị) | `item3_pipeline_light.jpg` (cùng trang) | `42a230f` |
| 1.1 | Quy trình từ dữ liệu thô đến sản phẩm | Trang 8, sơ đồ tải về → làm sạch → căn độ trễ công bố → nhãn EMP → không gian trạng thái → Lift → dashboard | `item3_pipeline_light.jpg` | `42a230f` |
| 1.2 | 02 User Stories cho 02 vai trò | Trang 10 "User Stories và wireframe": US1 cấp chiến lược (giám đốc rủi ro quỹ), US2 cấp chuyên viên (chuyên viên phân tích rủi ro quốc gia); nguyên văn câu trong `src/crisis_atlas/viz/stories.py` | `item8_page11_us1_light.jpg`, `item8_page11_us2_light.jpg` (trích dẫn story ở đầu mỗi bảng) | `81ef38c` |
| 1.3 | Chọn nhóm biểu đồ cho từng story | Trang 10, bảng "câu hỏi → dữ liệu → nhóm biểu đồ → biểu đồ trong app → vì sao" | `item7_ex_*.png` (cùng trang) | `81ef38c` |
| 1.3 | Wireframe dashboard | Trang 10; `scripts/make_wireframes.py` | `wireframe_us1.png`, `wireframe_us2.png` | `81ef38c` |
| 1.3 | Thuộc tính tiền chú ý và Gestalt | Trang 10, hai bảng chỉ rõ chỗ dùng màu, cường độ, tính gần, tương đồng, bao quanh, liên tục | `item7_ex_color_intensity.png`, `item7_ex_proximity.png`, `item7_ex_shape_similarity.png`, `item7_ex_enclosure.png`, `item7_ex_continuity.png`, `item7_ex_outline_figure_ground.png` | `81ef38c` |

## Cuối kỳ

| Mục | Yêu cầu | Trang hoặc biểu đồ | Ảnh chụp | Commit |
| --- | --- | --- | --- | --- |
| 2.1 | Phối màu HSL, đọc được khi in trắng đen và với người mù màu | `src/crisis_atlas/viz/colors.py` (thang xanh dương–cam, 4 màu pha khác độ sáng, marker dự phòng); `scripts/check_palette.py` (Machado 2009 + xám) | `palette_check.png`, `item1_m1_{light,dark}.jpg`, `item1_m3_{light,dark}.jpg`, `item1_m4_{light,dark}.jpg` | `1026784` |
| 2.1 | Tỷ lệ dữ liệu-mực, bỏ rác thị giác, sửa lỗi thiết kế | Trang 7 "Before After": các cặp trước/sau và bảng quyết định thiết kế (lỗi → quyết định → lý do); Module 1, 2, 4, 5 bỏ lưới đậm, chú giải rời, nhãn trực tiếp | `item2_beforeafter_pair2_light.jpg`, `item2_beforeafter_pair3_dark.jpg`, `item2_beforeafter_pair4_light.jpg`, `item2_m4_labels_light.jpg`, `item2_m5_labels_light.jpg` | `8d192b2` |
| 2.2 | Trực quan hóa phân phối | Trang 9 "Phân phối và bất định": 12 small multiples phân phối EMP (cùng thang trục, vạch trung bình, ngưỡng 3σ, 2σ, vùng hiệu chỉnh 1995–2005); phân phối Lift tiền khủng hoảng so với bình thường cho B, C, D | `item4_emp_distribution_light.jpg`, `item4_lift_distribution_dark.jpg` | `f925f9e` |
| 2.2 | Biểu diễn bất định, khoảng tin cậy | Trang 9: forest plot đọc từ `reports/ablation_bootstrap.csv`; Trang 3 (Module 3): Lift theo thời gian kèm dải theo k, ẩn khi thiếu láng giềng, ghi chú phương sai giữ lại và trustworthiness | `item5_forest_dark.jpg`, `item5_m3_lift_k_light.jpg`, `item5_m3_lift_k_blind_dark.jpg` | `9858447` |
| 2.3 | Trực quan hóa dữ liệu thiếu và cách xử lý | Trang 8: heatmap quốc gia × biến theo thời gian, phân biệt "có", "thay thế", "chưa công bố", "thiếu thật"; mô tả cách xử lý (chỉ điền xuôi, không nội suy ngược, theo độ trễ công bố) | `item3_coverage_light.jpg`, `item3_coverage_dark.jpg`, `item3_missing_vnm_light.jpg` | `42a230f` |
| 2.3 | Chuỗi thời gian | Trang 1 (Module 1, heatmap 5 lực × tháng), Trang 4 (Module 4, small multiples quanh khởi phát), Trang 3 (đường Lift) | `item1_m1_light.jpg`, `item1_m4_light.jpg`, `item5_m3_lift_k_light.jpg` | `1026784`, `8d192b2`, `9858447` |
| 2.3 | Dữ liệu không gian | Trang 2 (Module 2), bản đồ 12 nước chạy ngoại tuyến (đa giác Natural Earth 110m đóng gói trong repo), liên kết với heatmap bằng cú bấm; Trang 3 bấm điểm PCA đổi nước | `item6_map_2008-10_light.jpg`, `item6_map_2024-12_dark.jpg`, `item8_m3_click_mex_light.jpg` | `65dad79`, `98efe20` |
| 2.3 | Đánh giá mức đáp ứng so với 02 User Stories | Trang 11 "Đáp ứng User Stories": tiêu chí từng story → module → mức (đủ / một phần / chưa đánh giá) → bằng chứng; nhiệm vụ US1 và US2 trong mini user study (trang 5 và 6) | `item8_page11_us1_{light,dark}.jpg`, `item8_page11_us2_light.jpg`, `item8_us1_atlas_heatmap_{light,dark}.jpg`, `item8_us1_atlas_map_{light,dark}.jpg`, `item8_us1_baseline_lines_{light,dark}.jpg` | `98efe20` |
| 2.2, 2.3 | Chuỗi thời gian và kiểm định nhãn với nguồn ngoài (bổ sung sau rubric) | Trang 12 "Đối chiếu nhãn": phân tán mỗi sự kiện một điểm (tỷ giá tăng 12 tháng × EMP/ngưỡng 3σ) và hình ba tầng theo nước (EMP, phần do tỷ giá và dự trữ, tỷ giá tăng 12 tháng, năm L&V); case ở `docs/case_doi_chieu_nhan_LV.md` | `case_lv_overview_{light,dark}.jpg`, `case_lv_bra_{light,dark}.jpg`, `case_lv_chl_light.jpg`, `case_lv_patterns_dark.jpg`, `case_lv_chl_reserves_{light,dark}.jpg` | nhánh `feat/lv-crosscheck` |

## Những gì chưa làm được hoặc chưa kiểm chứng

- **Kết quả user study để trống có chủ đích.** Chưa có người tham gia; bảng kết quả ở trang 11 chỉ hiện "—" cho tới khi có nhật ký trong `user_study/responses/`. Hai dòng "Chưa đánh giá" của US1 và US2 chờ số này. Thao tác của bạn ghi trong `dolater.md`.
- **Đối chiếu với Laeven & Valencia chưa làm được** (trang IMF chặn tải bằng script; cần tải tay). Ngoài rubric nhưng ảnh hưởng báo cáo.
- **Chưa kiểm chứng:** in trắng đen trên giấy thật và với người mù màu thật (chỉ có mô phỏng); chạy hoàn toàn khi tắt mạng (đã kiểm tra không có yêu cầu tới CDN của Plotly, chưa thử rút mạng); thời gian một nhiệm vụ US1 (cần buổi thử với 1 người).
- **Ảnh chụp** là ảnh 800×500 lấy từ khung nhìn 1280×800, độ phân giải thấp hơn màn hình thật.
- **Điểm nghi ngờ ở phần phân tích (không tự sửa):** (1) 14 trong 32 đợt khởi phát (3σ) nằm ngoài mọi làn sóng đã định nghĩa (ghi ở `plan.md`); danh sách làn sóng trong config có thể cần bổ sung, nhưng đó là quyết định của bạn vì sẽ đổi kết quả; (2) ở ngưỡng 3σ mỗi làn sóng 2013, 2018, 2020, 2022 chỉ có 1–2 đợt nên Module 4 có ít bằng chứng; (3) với quy tắc chính ở chế độ historical, C − B có cận dưới cách 0 rõ hơn. D − B cũng có hai cận dưới dương, trong đó cận theo cụm làn sóng chỉ +0,0047. Hiệu Lift của D chỉ +0,01.
