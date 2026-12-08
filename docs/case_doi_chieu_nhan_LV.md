# Case: vì sao nhãn EMP lệch với khủng hoảng tiền tệ của Laeven & Valencia

Một ca chẩn đoán bằng biểu đồ, không đổi nhãn. Trang app: **"Đối chiếu nhãn"** (`app/pages/12_Đối_chiếu_nhãn.py`). Ảnh: `reports/figures/case_lv_*.jpg`. Số liệu: `reports/laeven_valencia_currency_check*.csv`, `data/processed/labels.csv`, `fx_reserves.csv`. Mọi con số dưới đây được test (`tests/test_label_audit.py`) đối chiếu với dữ liệu.

## 1. Vấn đề

Đặt nhãn EMP 3σ (theo tháng, ngưỡng riêng từng nước, chốt từ đầu) cạnh danh sách khủng hoảng tiền tệ của Laeven & Valencia 2018 (theo năm, đến 2017), cửa sổ ±1 năm đặt trước khi ghép:

- 9/13 khủng hoảng L&V của 12 nước trong 1995–2017 có đợt EMP 3σ gần (11/13 tính cả 2σ).
- Chỉ 8/24 đợt EMP 3σ trong cùng giai đoạn có khủng hoảng L&V gần.

Hai con số chỉ nói "lệch", không nói "vì sao". Câu hỏi của case: **lệch vì nhãn sai, vì hai định nghĩa khác nhau, hay vì dữ liệu?**

## 2. Biểu đồ dùng để trả lời

1. **Tổng quan** (ảnh `case_lv_overview_light.jpg`): mỗi sự kiện một điểm. Trục ngang: tỷ giá nội tệ/USD tăng nhiều nhất trong 12 tháng (thang log), gần với tiêu chí "mất giá từ 30%/năm" của L&V. Trục dọc: EMP tháng cao nhất so với ngưỡng 3σ của nước. Vạch 3σ, 2σ và mốc 30% chia bốn góc.
2. **Chi tiết một nước** (ảnh `case_lv_bra_light.jpg`, `case_lv_chl_light.jpg`): ba tầng chung trục thời gian: EMP/ngưỡng; EMP tách thành phần do tỷ giá và phần do dự trữ (đã kiểm: cộng lại đúng EMP đã lưu); tỷ giá tăng trong 12 tháng; dải xám là năm L&V ghi khủng hoảng.

## 3. Biểu đồ cho thấy gì: bốn kiểu lệch

| Kiểu | Sự kiện | Đọc từ biểu đồ |
| --- | --- | --- |
| **A. Mất giá dàn trải** (chỉ L&V, 4) | ARG 2013, BRA 2015, TUR 1996, ZAF 2015 | Tỷ giá tăng 39–93% trong 12 tháng nhưng EMP tháng cao nhất chỉ 0,49–0,94 ngưỡng 3σ. Brazil rõ nhất: tăng 68% năm 2015, EMP cao nhất 0,49. Ngưỡng của Brazil cao một phần vì giai đoạn hiệu chỉnh 1995–2005 chứa cú phá giá 1999 (EMP tháng đó bằng 2,47 lần ngưỡng), làm độ lệch chuẩn lớn. Hai trong bốn ca (ARG 2013, TUR 1996) vượt ngưỡng 2σ. |
| **B. Ngưỡng riêng nhỏ** (chỉ EMP, tỷ giá tăng dưới 30%, 9) | Ấn Độ 6, Chile 2, Nam Phi 1 | EMP vượt ngưỡng 3σ dù tỷ giá chỉ tăng 4–29%. Ngưỡng 3σ của Ấn Độ là 0,063, của Indonesia 0,529: cùng một cú sốc vừa phải là "khủng hoảng" ở Ấn Độ nhưng không ở Indonesia. |
| **C. Do dự trữ** (nhìn trên mọi đợt, 7/32) | ZAF 1996-04, MYS 1997-07, IDN 1997-12, CHL 1999-06, CHL 2007-08, IDN 2008-10, KOR 2008-10 | Ở tháng khởi phát, phần do dự trữ lớn hơn phần do tỷ giá. Chile 2007-08 là ca cực đoan: dự trữ giảm 15% chỉ trong một tháng khi tỷ giá đứng yên (−2% trong 12 tháng), trong khi tháng trước và tháng sau dự trữ đều tăng (+3,8%). Đã kiểm chuỗi dữ liệu: xem mục 6. |
| **D. L&V theo năm không ghi** (chỉ EMP, tỷ giá tăng từ 30%, 7) | CHL, IDN, KOR, MEX, TUR, ZAF 2008-10; ARG 2015-12 | Tỷ giá tăng 32–81% trong 12 tháng, EMP vượt ngưỡng. L&V không ghi các năm này; cách L&V tính theo năm và điều kiện "mất giá nhanh hơn năm trước ít nhất 10 điểm" có thể là lý do, chưa kiểm. |

## 4. Kết luận của case

- **Không có bằng chứng nhãn bị tính sai.** Mỗi kiểu lệch có một nguyên nhân nhìn thấy được trên biểu đồ, và nguyên nhân đó nằm ở **định nghĩa**: EMP theo tháng so với ngưỡng riêng từng nước (A, B), EMP tính cả dự trữ (C), L&V tính theo năm (A, D).
- **Hai giới hạn thật của nhãn đồ án** cần nêu trong báo cáo: (1) ngưỡng riêng từng nước hiệu chỉnh trên 1995–2005 làm ngưỡng cao ở nước có khủng hoảng lớn trong giai đoạn đó và thấp ở nước ít biến động, nên nhãn nhạy khác nhau giữa các nước; (2) nhãn theo tháng bỏ sót mất giá dàn trải trong năm.
- **Một điểm dữ liệu đã kiểm:** dự trữ của Chile tháng 8/2007 (mục 6): số liệu đúng như nguồn, nhưng đợt này nhiều khả năng là biến động dự trữ không do thị trường.

## 5. Hướng tiếp theo (bạn quyết; không hướng nào thay nhãn chính)

Theo CLAUDE.md, ngưỡng 3σ riêng từng nước là kịch bản chính đã chốt từ đầu và không đổi theo kết quả. Mọi hướng dưới đây hoặc là ghi chép, hoặc là **độ nhạy** báo cáo song song.

| # | Hướng | Giải quyết kiểu | Chi phí | Gợi ý |
| --- | --- | --- | --- | --- |
| 1 | Giữ nguyên nhãn, đưa case này vào báo cáo (mục 3.4 và giới hạn) và vào kịch bản bảo vệ | ghi nhận A–D | thấp, không chạy lại gì | **đã làm 2026-12-06** |
| 2 | Kiểm chuỗi dự trữ IMF của Chile quanh 8/2007 (có điểm gãy, đổi định nghĩa, chuyển quỹ không?) | C | thấp; chỉ đọc dữ liệu thô | **đã làm 2026-12-06** (mục 6) |
| 3 | Độ nhạy σ gộp: một ngưỡng chung cho 12 nước, chạy lại nhãn phụ, Lift và ablation dưới tên độ nhạy | B (và một phần A) | trung bình: dựng lại nhãn phụ và phân tích (~2 phút máy), thêm bảng | làm nếu còn thời gian |
| 4 | Độ nhạy theo mất giá tích lũy 12 tháng (ví dụ từ 30%) làm nhãn phụ thứ hai | A | trung bình | chỉ nếu hội đồng hỏi |
| 5 | Đổi cách hiệu chỉnh σ (giai đoạn khác, σ bền vững) | A, B | cao, và dễ thành "chỉnh sau khi xem kết quả" | không nên |

Tôi đề xuất **1 + 2 ngay**, **3** như một bảng độ nhạy nếu còn thời gian. Hướng 3 và 4 thêm phép tính mới nên cần bạn đồng ý riêng.

## 6. Kết quả hướng 2: kiểm dự trữ Chile tháng 8/2007

Trang 12, mục 4 (ảnh `case_lv_chl_reserves_light.jpg`); chỉ đọc `data/raw/imf_reserves_usd.csv` và `data/raw/wdi_reserves_usd_annual.csv`.

- **Không phải lỗi xử lý của đồ án.** Chuỗi thô của IMF đi từ 18,52 xuống 15,69 tỷ USD trong tháng 8/2007 (−15,3%). EMP đã lưu tách lại đúng từ con số này.
- **Năm 2007 dự trữ giảm thật trong số liệu chính thức:** World Bank ghi 19,40 tỷ USD cuối 2006 và 16,84 tỷ cuối 2007 (−13%), trùng với tháng 12 của IMF. World Bank lấy số của IMF nên đây không phải xác nhận độc lập.
- **Dạng dao động bất thường so với chính chuỗi đó:** trong 12 tháng tới 8/2007 có bốn tháng thay đổi từ ±10%: 12/2006 (+13,2%), 1/2007 (−10,7%), 4/2007 (+14,0%), 8/2007 (−15,3%). Tăng và giảm xen kẽ, không phải dự trữ hao dần dưới áp lực, và tỷ giá gần như đứng yên (−2% trong 12 tháng). Cả giai đoạn 1995–2005 chỉ có 1/132 tháng như vậy; 2006–2024 có 6/228.
- **Nguyên nhân (đã xác minh 2026-12-08).** Nguồn: Ngân hàng Trung ương Chile, *Boletín Mensual* tháng 11/2007, tr. 99, bảng "Activos de reservas internacionales: Contrapartida de las variaciones, apertura por sector y operaciones" (triệu USD). Tháng 8/2007 dự trữ giảm 2.819,2 triệu USD. Trong đó:
  - −2.726,0 triệu nằm ở cột "Depósitos y otros" của khu vực ngân hàng. Chú thích (4) của bảng định nghĩa cột này là tiền gửi qua đêm, tài khoản vãng lai và các khoản nợ khác của ngân hàng thương mại tại Ngân hàng Trung ương.
  - −261,4 triệu đến từ hợp đồng mua lại (pactos).
  - Mua bán ngoại tệ với ngân hàng (cột can thiệp) bằng **0,0**. Chính phủ trung ương góp +89,6 triệu.
  - Như vậy, các ngân hàng thương mại đã rút tiền gửi đô la khỏi Ngân hàng Trung ương. Đây không phải can thiệp bán ngoại tệ để đỡ đồng peso.
  - Cùng cột này cũng giải thích các bước nhảy trước đó: 1/2007 −1.797,9 triệu, 4/2007 +1.899,9 triệu.
  - Thời điểm trùng với đợt khan hiếm thanh khoản đô la toàn cầu tháng 8/2007. Mối liên hệ này là suy luận, bảng không ghi lý do.
- **Kết luận:** nhãn đúng theo công thức và dữ liệu. Đợt Chile 2007-08 là biến động bảng cân đối do ngân hàng rút tiền gửi ngoại tệ, không phải áp lực lên đồng peso. Đây là ví dụ cụ thể cho điểm yếu của thành phần dự trữ trong EMP: dự trữ gộp gồm cả tiền gửi ngoại tệ của ngân hàng tại Ngân hàng Trung ương. Nhãn giữ nguyên, không sửa sau khi đã xem kết quả.
- Ngưỡng "±10%" là ngưỡng kiểm dữ liệu, đặt trong config (`labels.cross_check.reserve_jump_pct`), không dùng cho nhãn.
