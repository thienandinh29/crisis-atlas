# Dữ liệu bản đồ

`world_110m.geojson`: ranh giới 177 nước, dùng cho bản đồ ở trang Exposure Matrix. Đóng gói trong repo để bản đồ hiển thị được khi không có
mạng (Plotly mặc định tải dữ liệu bản đồ từ cdn.plot.ly).

- **Nguồn:** Natural Earth, 1:110m Cultural Vectors, *Admin 0 – Countries*. Public domain (https://www.naturalearthdata.com/about/terms-of-use/).
- **Bản dùng:** `geojson/ne_110m_admin_0_countries.geojson` trong https://github.com/nvkelso/natural-earth-vector, tải ngày 2026-12-05,
  838.726 byte, sha256 `6866c877d39cba9c357620878839b336d569f8c662d3cfab4cb1dbe2d39c977f`.
- **Biến đổi:** `scripts/make_world_geojson.py` giữ mã ISO-3 (`ADM0_A3`) và tên, làm tròn tọa độ 3 chữ số thập phân. Không sửa hình học.
- **Lưu ý:** ranh giới là của Natural Earth; không phản ánh quan điểm về tranh chấp lãnh thổ.
