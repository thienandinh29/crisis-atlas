"""Một lệnh tải toàn bộ dữ liệu: `uv run python scripts/download_data.py`.

TODO (tuần 1): gọi các module trong crisis_atlas.data, ghi ra data/raw/.
"""

import sys

from crisis_atlas.config import RAW_DIR, sources


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")  # console Windows mặc định cp1252
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    groups = sources()
    for group, items in groups.items():
        for name, spec in items.items():
            print(f"[chưa làm] {group}.{name}: {spec.get('source')} {spec.get('series', '')}")


if __name__ == "__main__":
    main()
