"""Cổng 1: kiểm tra độ phủ dữ liệu theo nước × biến × năm.

TODO (tuần 1): đọc data/raw/, xuất bảng độ phủ ra reports/coverage.csv,
rồi chốt mốc bắt đầu và danh sách nước trong config/settings.yaml.
"""

import sys

from crisis_atlas.config import countries, settings


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")  # console Windows mặc định cp1252
    p = settings()["period"]
    print(f"Giai đoạn dự kiến: {p['start']} → {p['end']}, {len(countries())} nước")


if __name__ == "__main__":
    main()
