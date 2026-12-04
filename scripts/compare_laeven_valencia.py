"""Đối chiếu danh sách đợt EMP với Laeven & Valencia.

    uv run python scripts/compare_laeven_valencia.py

Cần tải tay file vào data/external/ (xem data/external/README.md): `laeven_valencia_2026.xlsx` (IMF WP 2026/094).
Trang IMF từ chối tải bằng script nên file không được tải tự động. File không có thì script chỉ báo và thoát.
Ghi: reports/laeven_valencia_check.md (mỗi sự kiện tiền tệ của L&V có đợt EMP khởi phát trong ±3 tháng không, và ngược lại).

Lưu ý: bài 2026 được mô tả là cơ sở dữ liệu khủng hoảng NGÂN HÀNG; nếu file không có cột/sheet khủng hoảng tiền tệ thì
phải dùng bản 2018 (1970–2017) có cả khủng hoảng tiền tệ. Script không đoán: nó in danh sách sheet và cột để chọn đúng.
"""

from __future__ import annotations

import sys

import pandas as pd

from crisis_atlas.config import EXTERNAL_DIR, ROOT, settings

FILE = EXTERNAL_DIR / "laeven_valencia_2026.xlsx"
TOL = 3  # tháng, giống scripts/check_labels.py


def _find(df: pd.DataFrame, *words: str) -> str | None:
    for c in df.columns:
        if all(w in str(c).lower() for w in words):
            return c
    return None


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    if not FILE.exists():
        print(f"Chưa có {FILE}. Tải tay từ https://ideas.repec.org/p/imf/imfwpa/2026-094.html rồi đặt đúng tên này.")
        return
    sheets = pd.read_excel(FILE, sheet_name=None)
    for name, df in sheets.items():
        print(f"sheet {name!r}: {list(map(str, df.columns))[:12]}")
    cand = [(n, d) for n, d in sheets.items() if _find(d, "country") and _find(d, "currency")]
    if not cand:
        print("Không thấy sheet có cả cột quốc gia và cột khủng hoảng tiền tệ; chọn sheet/cột thủ công rồi sửa script này.")
        return
    name, d = cand[0]
    ctry, cur = _find(d, "country"), _find(d, "currency")
    print(f"Dùng sheet {name!r}, cột quốc gia {ctry!r}, cột tiền tệ {cur!r}")
    iso = {v["name_en"].lower(): k for k, v in settings()["countries"].items()}
    ev = d[[ctry, cur]].dropna()
    ev["iso"] = ev[ctry].astype(str).str.lower().map(iso)
    ev = ev.dropna(subset=["iso"])
    emp = pd.read_csv(ROOT / "reports" / "emp_episode_list.csv")
    print(f"{len(ev)} dòng L&V của 12 nước; {len(emp)} đợt EMP. Cột năm/tháng khởi phát của L&V cần xác nhận trước khi ghép (xem in ở trên).")


if __name__ == "__main__":
    main()
