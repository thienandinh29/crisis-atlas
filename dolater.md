# Việc bạn tự làm hoặc tự kiểm

Những việc tôi (Claude) không làm thay được: cần tài khoản, người thật, máy của bạn, hoặc phán đoán của bạn. Mỗi mục ghi **vì sao** và **làm thế nào**. Đánh dấu `[x]` khi xong. File được cập nhật sau mỗi hạng mục rubric; mục mới ghi ngày thêm.

Tiến độ chung: [plan.md](plan.md). Nhật ký: [log.md](log.md).

## Ngay bây giờ

- [ ] **Đồng bộ checkout chính.** `D:\anthien\lmao\ProjectK` đã lên `master` mới nhất, nhưng `data/processed/` ở đó vẫn là bản dựng trước khi sửa kênh VIX (`ka_open`). App chạy ở đó sẽ hiện số cũ. Chạy trong thư mục đó:
  ```powershell
  uv run python scripts/build_panel.py
  ```
  ```powershell
  uv run python scripts/build_analysis.py
  ```
  Server Streamlit cũ ở cổng 8501 cũng cần tắt rồi chạy lại.
- [ ] **Repo đang riêng tư** (`thienandinh29/crisis-atlas`) vì `user_study/cases.csv` lộ các ca study. Chỉ chuyển về công khai **sau khi** chạy xong user study:
  ```powershell
  gh repo edit thienandinh29/crisis-atlas --visibility public --accept-visibility-change-consequences
  ```

## Dữ liệu

- [x] ~~**Tải Laeven & Valencia bằng tay.**~~ Xong 2026-12-06: file 2026 đã có, nhưng chỉ có khủng hoảng **ngân hàng** theo năm (không có cột tiền tệ), nên chỉ đối chiếu mô tả được. Bản 2018 (có khủng hoảng tiền tệ theo năm, đến 2017) cũng đã có và đã ghép (xem mục dưới). Ghi chú cũ: Trang IMF chặn tải bằng script. Lấy file từ https://ideas.repec.org/p/imf/imfwpa/2026-094.html, đặt vào `data/external/laeven_valencia_2026.xlsx`, rồi báo tôi để viết bước ghép. Kiểm tra file có cột **khủng hoảng tiền tệ** không (bản 2026 được mô tả là khủng hoảng ngân hàng); nếu không có, cần bản 2018 (1970–2017).
- [ ] **Quyết định hai điểm nghi ngờ từ đối chiếu L&V 2018** (tôi không sửa gì): (1) Brazil 2015 và Nam Phi 2015 là khủng hoảng tiền tệ theo L&V mà EMP không có đợt nào ở cả 3σ lẫn 2σ; (2) Ấn Độ (6 đợt, ngưỡng 0,06) và Chile (3 đợt) có đợt EMP 3σ mà L&V không ghi khủng hoảng tiền tệ nào. Cả hai gắn với việc ngưỡng tính riêng từng nước; muốn thì tôi chạy thêm độ nhạy với σ gộp (không đổi kết quả chính), hoặc bạn chỉ ghi chúng vào phần giới hạn như bản nháp đang làm. Xem `reports/laeven_valencia_currency_check.md`.
- [ ] **Ghi ngày tải và phiên bản** các file tải tay (GPR, Chinn–Ito, Laeven & Valencia, GeoJSON bản đồ) vào `docs/02_Nhat_ky_du_lieu.docx`.

## User study

- [ ] **Tuyển 8 người** (tối thiểu 5 nếu thiếu, khi đó báo cáo là đánh giá định tính).
- [ ] **Chạy thử toàn bộ quy trình với 1 người** (khoảng 25 phút sau khi thêm nhiệm vụ US1), sửa câu chữ chỗ nào người đó hiểu sai. Thử riêng 4 nhiệm vụ US1 (U1–U4, trang Blind Replay và Baseline, chọn "US1" ở đầu trang): mỗi nhiệm vụ nên xong trong khoảng 2 phút; nếu lâu hơn nhiều thì báo tôi để giảm số nhiệm vụ.
- [ ] **Giữ file đáp án ngoài git:** `user_study/cases_key.csv` và `user_study/us1_tasks_key.csv` chỉ nằm trên máy bạn (máy khác chạy US1 mà thiếu file này thì app báo không chấm được). Đừng gửi cho người tham gia, đừng chụp màn hình có đáp án.
- [ ] **Lưu nhật ký sau mỗi buổi:** ở trang Blind Replay và Baseline bấm "Tải nhật ký (CSV)", đặt file vào `user_study/responses/` (thư mục không đưa lên git). Trang "Đáp ứng User Stories" tự tính bảng kết quả mô tả từ đó; cột "Chưa đánh giá" của hai story bạn tự cập nhật trong `src/crisis_atlas/viz/stories.py` (`EVALUATION`) sau khi có số.

## Báo cáo và bảo vệ

- [ ] **Mở `docs/01_Bao_cao_do_an_v2.docx` bằng Word và xem bố cục** (tôi kiểm tra được số trang, số ảnh, độ rộng bảng, chưa xem được hình thật). Từ nay file này là bản nháp đầy đủ (tóm tắt, chương 1–8, phụ lục); chữ đỏ `[CẦN ĐIỀN]` là chỗ chỉ bạn điền được (Ctrl+F): kết quả user study, quyết định có tải bản L&V 2018 hay không, câu trả lời Q3, ngày tải dữ liệu, phụ lục C. Sau khi bạn sửa tay file này, **đừng chạy** `uv run python scripts/make_docs.py --v2` nữa (sẽ ghi đè).
- [ ] **Đọc `docs/rubric_mapping.md`** và điền đủ ảnh thay chỗ nào bạn muốn ảnh độ phân giải cao hơn (ảnh hiện là 800×500).
- [ ] **Đọc lại cách diễn giải ablation** trước khi đưa vào báo cáo: với quy tắc chính, D tự nó không tách được tháng tiền khủng hoảng (+0,01); D − B dương là do B tệ đi. Chỉ C − B (historical) có khoảng tin cậy nằm hẳn trên 0. Đừng viết "kết hợp nội tại + ngoại lực tốt hơn".
- [ ] **Đọc lại chương 2 của báo cáo với từng bài gốc.** Tôi viết mô tả mỗi bài từ hiểu biết chung, chưa mở bài nào; sai ý nào thì sửa, và xác nhận tên tác giả Ostrensky & Frota (2023).
- [ ] **Chọn bản kịch bản bảo vệ.** `docs/04_Kich_ban_bao_ve.docx` còn ba câu không khớp kết quả (Fed 2013, "Lift cho thấy vùng nguy hiểm", "so 1997 với 2020"). Bản khớp số liệu ở `docs/kich_ban_bao_ve_v2.md`; đọc, sửa giọng, rồi chép vào Word hoặc dùng luôn. Tôi không sửa file Word của bạn.
- [ ] **Chạy thử `user_study/protocol_us1_us2.md` với 1 người và đo giờ.** Ước lượng 30 phút là của tôi, chưa đo; bản Word `docs/03_User_study.docx` ghi 20 phút cho riêng US2.
- [ ] **Slide và video 2 phút:** tôi chưa làm; nếu muốn tôi soạn khung slide từ kịch bản v2 thì báo.
- [ ] **Quyết định câu chuyện "Fed thắt chặt 2013"** trong kịch bản bảo vệ: chuỗi lãi suất Fed phẳng năm 2013 (taper tantrum là lợi suất dài hạn). Dùng 2022 hoặc 2004–06 thay thế, hoặc yêu cầu thêm lợi suất 10 năm (đổi định nghĩa lực, cần bạn quyết).
- [ ] **Quyết định Module 4 dùng 3σ hay 2σ** làm mặc định khi trình bày: ở 3σ các làn sóng 2013, 2018, 2020, 2022 chỉ có 1–2 đợt.
- [ ] **Quay video dự phòng 2 phút** (đề xuất yêu cầu).

## Kiểm tra bằng mắt (tôi đã chụp, nhưng bạn cần xem trên máy mình)

- [ ] Mở app trên máy bạn ở **cả theme sáng và tối** (Streamlit: menu ⋮ → Settings → Theme).
- [ ] **In thử trắng đen** một trang có màu pha (Module 3) để chắc 4 pha vẫn phân biệt được trên giấy. Theo mô phỏng, độ sáng 4 pha cách nhau ít nhất 19,9 L* và có marker riêng; máy in thật có thể khác.
- [ ] **Xem `reports/figures/palette_check.png`** (thêm 2026-12-05): nếu bạn hoặc người quen bị mù màu, nhờ họ xác nhận 4 pha và hai đầu thang xanh dương–cam phân biệt được.
