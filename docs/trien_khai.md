# Đóng gói và triển khai app (phương án c)

Đường chính là app công khai. Phương án dự phòng là bản zip có sẵn dữ liệu đã xử lý, chạy trên máy.
Cả hai bản đều dựng bằng một script và không tải hay tính lại gì. Script chỉ chép những file đã có.

## 0. Dựng dữ liệu trước (trong checkout dùng để đóng gói)

```powershell
uv run python scripts/build_panel.py
```
```powershell
uv run python scripts/build_analysis.py
```

Sau bước này, `git status` không được báo file nào trong `reports/` thay đổi. Nếu có thay đổi, dữ liệu đã khác với số trong báo cáo, nên dừng lại trước khi đóng gói.

## 1. Hai bản

| Bản | Lệnh | Có danh sách ca study | Có đáp án | Dùng cho |
| --- | --- | --- | --- | --- |
| public | `uv run python scripts/package_app.py --profile public` | không | không | Streamlit Community Cloud |
| study | `uv run python scripts/package_app.py --profile study --zip` | có | chỉ khi thêm `--with-keys` | máy chạy user study, dự phòng khi mất mạng |

Kết quả nằm trong `dist/` (không commit). Mỗi bản có `PACKAGE_MANIFEST.json` ghi commit, thời điểm đóng gói và mã băm của từng file dữ liệu.
Script tự hủy gói nếu thấy file đáp án hoặc phản hồi người tham gia ở chỗ không được phép.

Bản public không có `user_study/cases.csv` và `us1_tasks.csv`. Ở bản này, chế độ nghiên cứu (trang 5, 6) báo thiếu file, còn chế độ tự do chạy đủ.
Lý do: người tham gia có thể mở app công khai trước buổi study.

## 2. Chạy bản dự phòng trên máy

Giải nén `dist/crisis_atlas_study.zip`, mở PowerShell trong thư mục vừa giải nén:

```powershell
uv run --no-dev streamlit run app/Home.py
```

Máy chưa có uv thì dùng pip:

```powershell
python -m venv .venv; .venv\Scripts\pip install -r requirements.txt; .venv\Scripts\streamlit run app/Home.py
```

Lần đầu cần mạng để cài thư viện. Sau đó app chạy không cần mạng, kể cả bản đồ (GeoJSON đi kèm).
Để chạy hoàn toàn không mạng, cài sẵn trên máy đó trước buổi bảo vệ.

## 3. Đưa bản public lên Streamlit Community Cloud (bạn làm, cần tài khoản)

Repo chính không chứa dữ liệu (quy tắc trong CLAUDE.md), nên app công khai cần một repo riêng chỉ chứa thư mục gói:

1. Tạo repo mới trên GitHub, ví dụ `crisis-atlas-app`.
2. Đẩy nội dung `dist/crisis_atlas_public/` lên repo đó:
   ```powershell
   cd dist/crisis_atlas_public; git init; git add .; git commit -m "CRISIS ATLAS app package"; git branch -M main; git remote add origin https://github.com/<tài khoản>/crisis-atlas-app.git; git push -u origin main
   ```
3. Vào https://share.streamlit.io, đăng nhập bằng GitHub, chọn **Create app**, chọn repo `crisis-atlas-app`, nhánh `main`, file `app/Home.py`. Trong **Advanced settings** chọn Python 3.11.
4. Mở link app, đi qua cả 13 trang (Gate 3). Ghi link vào báo cáo và kịch bản bảo vệ.

Cập nhật app sau này: đóng gói lại, chép đè vào repo `crisis-atlas-app`, commit và push. Streamlit tự dựng lại.

**Chưa kiểm chứng:**
- Streamlit Cloud cài thư viện từ `uv.lock` hay `requirements.txt`. Cả hai đều có trong gói và cùng phiên bản.
- Thời gian dựng lần đầu và giới hạn RAM của gói miễn phí (gói khoảng 15 MB dữ liệu, các trang đều đọc CSV và cache).
- Repo `crisis-atlas-app` riêng tư thì app có công khai được không. Nếu không, để repo này công khai: nó chỉ chứa dữ liệu đã xử lý và mã, không có danh sách ca hay đáp án.
