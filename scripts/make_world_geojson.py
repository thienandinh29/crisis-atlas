"""Rút gọn ranh giới nước Natural Earth 110m thành file nhỏ đóng gói trong repo (bản đồ chạy offline).

    uv run python scripts/make_world_geojson.py <đường dẫn ne_110m_admin_0_countries.geojson>

Nguồn: Natural Earth, 1:110m Cultural Vectors, Admin 0 – Countries (public domain, https://www.naturalearthdata.com/about/terms-of-use/),
bản GeoJSON ở https://github.com/nvkelso/natural-earth-vector/blob/master/geojson/ne_110m_admin_0_countries.geojson.
File gốc phải đặt ngoài repo; script chỉ ĐỌC nó như dữ liệu JSON (không chạy gì).

Giữ lại: mã ISO-3 (ADM0_A3, dùng làm khóa ghép với panel) và tên; làm tròn tọa độ 3 chữ số thập phân (~100 m, dư cho tỷ lệ 1:110m).
Ghi: src/crisis_atlas/viz/assets/world_110m.geojson
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "src" / "crisis_atlas" / "viz" / "assets" / "world_110m.geojson"


def _round(coords, nd=3):
    return [round(coords[0], nd), round(coords[1], nd)] if isinstance(coords[0], (int, float)) else [_round(c, nd) for c in coords]


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    src = Path(sys.argv[1])
    raw = src.read_bytes()
    g = json.loads(raw.decode("utf-8"))
    feats = [{"type": "Feature", "id": f["properties"]["ADM0_A3"],
              "properties": {"iso3": f["properties"]["ADM0_A3"], "name": f["properties"]["NAME"]},
              "geometry": {"type": f["geometry"]["type"], "coordinates": _round(f["geometry"]["coordinates"])}} for f in g["features"]]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"type": "FeatureCollection", "features": feats}, separators=(",", ":")), encoding="utf-8")
    print(f"{len(feats)} nước; nguồn {len(raw)} byte (sha256 {hashlib.sha256(raw).hexdigest()[:16]}…) -> {OUT} {OUT.stat().st_size} byte")


if __name__ == "__main__":
    main()
