# Việc bạn tự làm hoặc tự kiểm

Những việc tôi (Claude) không làm thay được: cần tài khoản, người thật, máy của bạn, hoặc phán đoán của bạn. Mỗi mục ghi **vì sao** và **làm thế nào**. Đánh dấu `[x]` khi xong. File được cập nhật sau mỗi hạng mục rubric; mục mới ghi ngày thêm.

Tiến độ chung: [plan.md](plan.md). Nhật ký: [log.md](log.md).

## Ngay bây giờ

- [x] ~~**Đồng bộ checkout chính.**~~ Kiểm 2026-12-06: dựng lại từ đầu trong worktree cho ra `data/processed/` giống từng byte với checkout chính, và `reports/` không đổi, nên dữ liệu ở đó đã là bản sau khi sửa `ka_open`. Nếu server Streamlit cũ ở cổng 8501 chạy từ trước 2026-12-05 thì vẫn nên khởi động lại.
- [ ] **Đưa app lên mạng (Gate 3).** Làm theo `docs/trien_khai.md` mục 3: tạo repo riêng (ví dụ `crisis-atlas-app`), đẩy thư mục `dist/crisis_atlas_public/` lên, rồi tạo app trên https://share.streamlit.io với file `app/Home.py`, Python 3.11. Xong thì đi qua cả 13 trang và ghi link vào báo cáo và kịch bản. Repo gói có dữ liệu đã xử lý và dữ liệu thô từ IMF, World Bank, BIS, FRED, GPR, Chinn–Ito; tự xem điều khoản phân phối lại của từng nguồn trước khi để repo công khai.
- [ ] **Mang bản dự phòng theo khi bảo vệ:** `dist/crisis_atlas_study.zip` (đóng gói lại sau mỗi lần sửa code). Bản mới nhất (commit 6ba9e33, 2026-12-08) đã chép vào `D:nthien\lmao\ProjectK\dist\`. Cài thử trên máy sẽ dùng để trình bày trước ngày bảo vệ, vì lần cài đầu cần mạng.
- [ ] **Repo đang riêng tư** (`thienandinh29/crisis-atlas`) vì `user_study/cases.csv` lộ các ca study. Chỉ chuyển về công khai **sau khi** chạy xong user study:
  ```powershell
  gh repo edit thienandinh29/crisis-atlas --visibility public --accept-visibility-change-consequences
  ```

## Dữ liệu

- [x] ~~**Tải Laeven & Valencia bằng tay.**~~ Xong 2026-12-06: file 2026 đã có, nhưng chỉ có khủng hoảng **ngân hàng** theo năm (không có cột tiền tệ), nên chỉ đối chiếu mô tả được. Bản 2018 (có khủng hoảng tiền tệ theo năm, đến 2017) cũng đã có và đã ghép (xem mục dưới). Ghi chú cũ: Trang IMF chặn tải bằng script. Lấy file từ https://ideas.repec.org/p/imf/imfwpa/2026-094.html, đặt vào `data/external/laeven_valencia_2026.xlsx`, rồi báo tôi để viết bước ghép. Kiểm tra file có cột **khủng hoảng tiền tệ** không (bản 2026 được mô tả là khủng hoảng ngân hàng); nếu không có, cần bản 2018 (1970–2017).
- [x] ~~**Chọn hướng tiếp theo cho case đối chiếu nhãn**~~ Bạn chọn hướng 1 và 2 (2026-12-06), đã làm: case vào báo cáo v2 và kịch bản bảo vệ; dự trữ Chile 8/2007 đã kiểm (số liệu đúng như nguồn IMF, nhiều khả năng biến động không do thị trường). **Còn lại nếu muốn:** (a) ~~tìm nguyên nhân Chile 8/2007~~ xong 2026-12-08: ngân hàng rút tiền gửi đô la khỏi NHTW (xem case doc mục 6); (b) độ nhạy σ gộp (hướng 3), cần bạn đồng ý.
- [ ] **Ghi ngày tải và phiên bản** các file tải tay vào `docs/02_Nhat_ky_du_lieu.docx`. Mình đã tra sẵn (2026-12-08): chép bảng ở `docs/ra_soat_nguon.md` mục 2.

## User study

- [ ] **Chạy với 3 người** (chốt 2026-12-08: hướng kết hợp, walkthrough + khoảng 3 người; báo cáo là đánh giá định tính). Dùng mã P1, P3, P5; làm theo `user_study/materials/checklist_dieu_phoi.md`, đưa người tham gia đọc `user_study/materials/huong_dan_nguoi_tham_gia.md`. Người đầu tiên coi như chạy thử: sau người đó, báo mình chỗ nào bị kẹt. Xong thì gửi mình ghi chú quan sát (không tên) để viết kết quả. Bản walkthrough đã có: `docs/danh_gia_walkthrough.md`.
- [ ] **Đóng gói lại bản study** trước buổi chạy nếu bạn chạy từ file zip: `uv run python scripts/package_app.py --profile study --zip` (code study đổi 2026-12-08).
- [ ] **Chạy thử toàn bộ quy trình với 1 người** (khoảng 25 phút sau khi thêm nhiệm vụ US1), sửa câu chữ chỗ nào người đó hiểu sai. Thử riêng 4 nhiệm vụ US1 (U1–U4, trang Blind Replay và Baseline, chọn "US1" ở đầu trang): mỗi nhiệm vụ nên xong trong khoảng 2 phút; nếu lâu hơn nhiều thì báo tôi để giảm số nhiệm vụ.
- [ ] **Giữ file đáp án ngoài git:** `user_study/cases_key.csv` và `user_study/us1_tasks_key.csv` chỉ nằm trên máy bạn (máy khác chạy US1 mà thiếu file này thì app báo không chấm được). Đừng gửi cho người tham gia, đừng chụp màn hình có đáp án.
- [ ] **Lưu một CSV cuối phiên cho mỗi người.** Sau khi làm xong cả Blind Replay và Baseline, bấm "Tải nhật ký (CSV)" một lần và lưu thành `P<n>.csv` trong `user_study/responses/` (thư mục không đưa lên git). Trang "Đáp ứng User Stories" tự tổng hợp kết quả. Cập nhật mức "Chưa đánh giá" trong `src/crisis_atlas/viz/stories.py` (`EVALUATION`) sau khi có số liệu.

## Báo cáo và bảo vệ

- [ ] **Mở `docs/01_Bao_cao_do_an_v2.docx` bằng Word và xem bố cục** (tôi kiểm tra được số trang, số ảnh, độ rộng bảng, chưa xem được hình thật). Từ nay file này là bản nháp đầy đủ (tóm tắt, chương 1–8, phụ lục); chữ đỏ `[CẦN ĐIỀN]` là chỗ chỉ bạn điền được (Ctrl+F): kết quả user study, quyết định có tải bản L&V 2018 hay không, câu trả lời Q3, ngày tải dữ liệu, phụ lục C. Sau khi bạn sửa tay file này, **đừng chạy** `uv run python scripts/make_docs.py --v2` nữa (sẽ ghi đè).
- [ ] **Đọc `docs/rubric_mapping.md`** và điền đủ ảnh thay chỗ nào bạn muốn ảnh độ phân giải cao hơn (ảnh hiện là 800×500).
- [x] **Sửa cách diễn giải ablation.** Với quy tắc chính 3σ ở chế độ historical, C − B có cận dưới cách 0 rõ hơn. D − B cũng có hai cận dưới dương (+0,0252 theo cụm đợt và +0,0047 theo cụm làn sóng). Hiệu Lift của D chỉ +0,01 và hai khoảng của D − C đều chứa 0.
- [ ] **Sửa chương 2 theo `docs/ra_soat_nguon.md` mục 1** (mình tra 2026-12-08, chỉ đọc tóm tắt): tên tác giả Ostrensky & da Frota đã xác nhận, cần thêm tập/trang/DOI; câu về chỉ số EMP của Eichengreen–Rose–Wyplosz thay bằng đoạn đã chốt 2026-12-08 (mục 1.1: dùng dạng hai thành phần của KLR 1998); thêm Laeven & Valencia 2018 vào danh mục.
- [x] ~~**Chọn bản kịch bản bảo vệ.**~~ Chốt 2026-12-06: dùng `docs/kich_ban_bao_ve_v2.md`. **Còn lại:** đọc to, sửa giọng, bấm giờ.
- [ ] **Thêm ba ý hạn chế vào mục 7.2 của `docs/01_Bao_cao_do_an_v2.docx` bằng tay** (chốt 2026-12-06: không làm thêm phân tích, ghi vào hạn chế). Mình đã sửa script sinh báo cáo nhưng không chạy lại để khỏi ghi đè bản bạn sửa. Ba gạch đầu dòng cần chép vào cuối mục 7.2 (văn bản đầy đủ ở `scripts/report_v2.py`, tìm "Proxy nợ ngắn hạn yếu"): proxy nợ ngắn hạn yếu ở Argentina, Thái Lan, Nam Phi; lực Fed là lãi suất ngắn hạn nên không thấy cú sốc 2013; chưa có nhãn phụ theo mất giá cộng dồn 12 tháng; và câu cuối "Các hướng trên được cân nhắc và cố ý để lại". Các ý ngưỡng gộp, làn sóng, baseline đã có sẵn trong 7.2.
- [ ] **Chạy thử `user_study/protocol_us1_us2.md` với 1 người và đo giờ.** Ước lượng 30 phút là của tôi, chưa đo; bản Word `docs/03_User_study.docx` ghi 20 phút cho riêng US2.
- [ ] **Slide (bản v3, 2026-12-09):** https://claude.ai/artifact/NouPxMkS6wcWDeQgZ8Dgbz (14 slide chính theo khung v3, thêm 6 slide dự phòng sau slide kết; lời thoại nằm trong ghi chú từng slide). Việc của bạn: điền chỗ trong ngoặc vuông (họ tên, mã SV, GVHD, ngày bảo vệ ở slide bìa; số liệu user study ở slide "Người dùng"; link app và repo ở slide cuối); xem từng slide ở chế độ trình chiếu; tải PDF dự phòng (Share › Export). Nếu sửa tay trên trang slide thì đừng nhờ mình sinh lại cả bộ bằng `scripts/make_slide_deck.py`, vì sẽ đè chỗ bạn sửa; nhờ mình sửa từng slide.
- [ ] **Video dự phòng 2 phút:** chưa làm.
- [x] ~~**Quyết định câu chuyện "Fed thắt chặt 2013"**~~ Bạn chốt 2026-12-06: 2017–18 là câu chuyện chính, 2022–23 để đối chiếu; định nghĩa lực Fed giữ nguyên. Kịch bản v2 mục 2 đã viết lại. **Còn lại:** đọc to đoạn đó và bấm giờ (mục 2 tăng lên 2 phút, mục 5 giảm còn 1 phút).
- [x] ~~**Quyết định Module 4 dùng 3σ hay 2σ**~~ Chốt 2026-12-06: mặc định vẫn 3σ; thêm chế độ "Nặng vs chỉ vượt 2σ" để so đợt nặng với đợt nhẹ (hai nhóm không chung đợt). **Còn lại:** quyết định có đưa chế độ này vào kịch bản bảo vệ (mục 5) không; mình chưa sửa kịch bản.
- [ ] **Quay video dự phòng 2 phút** (đề xuất yêu cầu).

- [ ] **Báo cáo v3 (2026-12-09):** mở `docs/01_Bao_cao_do_an_v3.docx` bằng Word, xem bố cục, điền 6 chỗ [CẦN ĐIỀN], chép những đoạn bạn đã sửa tay ở v2 sang. Từ giờ sửa tay trên v3; `scripts/report_v3.py` sẽ không ghi đè nếu không có `--force`.

- [x] ~~**Chạy user study 3 người**~~ xong 2026-12-09 (P1, P3, P5). Kết quả: `docs/ket_qua_user_study.md`. Đã xác nhận cả ba người không chuyên. Đã làm cải tiến sau study: giải thích chỉ số bằng lời thường và nhãn "↑ xấu / ↓ xấu" (2026-12-09). **Còn lại nếu muốn:** chế độ đọc nhanh; chụp lại ảnh trang Baseline và Blind Replay cho báo cáo.

- [ ] **Deck giữa kỳ (2026-12-09):** https://claude.ai/artifact/ERTTWUGwCXgq2tDTBgdThr (13 slide, rubric 1.1–1.3, lời thoại trong ghi chú). Điền tên, mã SV, GVHD, ngày ở slide bìa và link app ở slide kết; đọc to và bấm giờ (mình giả định 10 phút). Nếu sửa tay trên trang slide, nhờ mình sửa từng slide, đừng sinh lại cả bộ.

## Kiểm tra bằng mắt (tôi đã chụp, nhưng bạn cần xem trên máy mình)

- [ ] Mở app trên máy bạn ở **cả theme sáng và tối** (Streamlit: menu ⋮ → Settings → Theme).
- [ ] **In thử trắng đen** một trang có màu pha (Module 3) để chắc 4 pha vẫn phân biệt được trên giấy. Theo mô phỏng, độ sáng 4 pha cách nhau ít nhất 19,9 L* và có marker riêng; máy in thật có thể khác.
- [ ] **Xem `reports/figures/palette_check.png`** (thêm 2026-12-05): nếu bạn hoặc người quen bị mù màu, nhờ họ xác nhận 4 pha và hai đầu thang xanh dương–cam phân biệt được.
