# CRISIS ATLAS

**Hình học của khủng hoảng: trực quan hóa ngoại lực và hành trình của các nền kinh tế trước khi sụp đổ.**
Đồ án môn Trực quan hóa dữ liệu. Đề xuất gốc: [docs/references/proposal_original.md](docs/references/proposal_original.md).

12 nền kinh tế mới nổi × 1995–2024 × theo tháng. Năm module liên kết: Global Force Spectrum,
Exposure Matrix, Economic State Space, Crisis Fingerprint, Blind Replay.

## Cài đặt

Cần [uv](https://docs.astral.sh/uv/) và Python 3.11.

```powershell
uv sync
```

Thêm UMAP (tùy chọn): `uv sync --extra umap`.

## Lệnh chính

| Việc | Lệnh |
| --- | --- |
| Tải dữ liệu | `uv run python scripts/download_data.py` |
| Kiểm tra độ phủ (cổng 1) | `uv run python scripts/check_coverage.py` |
| Dựng bảng quốc gia–tháng và nhãn EMP | `uv run python scripts/build_panel.py` |
| Kiểm tra nhãn với các đợt nổi tiếng | `uv run python scripts/check_labels.py` |
| PCA, Neighborhood Lift, ablation (thêm `--quick` để bỏ ablation) | `uv run python scripts/build_analysis.py` |
| Chọn 8 ca cho mini user study | `uv run python scripts/select_cases.py` |
| Chạy app | `uv run streamlit run app/Home.py` |
| Chạy test | `uv run pytest` |
| Lint | `uv run ruff check .` |
| Notebook | `uv run jupyter lab` |
| Dựng lại các file Word khung | `uv run python scripts/make_docs.py` |

Mini user study: giao diện A = trang 5 (Blind Replay), giao diện B = trang 6 (Baseline chuỗi thời gian); bật "Chế độ nghiên cứu" và nhập mã P1–P8.

Nhật ký công việc: [log.md](log.md). Kế hoạch và quyết định: [plan.md](plan.md).

## Cấu trúc

```
config/            settings.yaml (tham số đã chốt), sources.yaml (mã chuỗi dữ liệu)
data/raw|interim|processed   dữ liệu sinh ra, không commit
data/external/     file tải tay (GPR, Chinn–Ito, Laeven–Valencia)
src/crisis_atlas/  data · features · labels · analysis · viz
scripts/           lệnh chạy một bước
app/               Streamlit: Home.py + pages/1..5
notebooks/         khám phá
docs/              file Word: đề xuất, báo cáo, nhật ký dữ liệu, user study, kịch bản bảo vệ, kế hoạch
reports/figures/   hình xuất ra cho báo cáo và slide
user_study/        tài liệu và phản hồi (phản hồi không commit)
tests/
```

## Nguyên tắc chống rò rỉ (áp dụng cả khi chỉ vẽ)

1. Không dùng thông tin trong cửa sổ tương lai dùng để tính nhãn.
2. Biến năm chỉ xuất hiện từ tháng được công bố, không nội suy ngược.
3. Blind Replay: chuẩn hóa và PCA fit đến hết 2005 rồi đóng băng; chỉ phát lại từ 2006.
4. Tháng khủng hoảng và 6 tháng sau không được tính là "bình thường".
