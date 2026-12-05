"""Hạng mục 6: bản đồ choropleth offline, liên kết với Module 2."""

import json
import os

import numpy as np
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from crisis_atlas.config import PROCESSED_DIR, ROOT, settings
from crisis_atlas.viz import ui
from crisis_atlas.viz.worldmap import ASSET, choropleth_fig, world_geojson, world_ids

needs_data = pytest.mark.skipif(not (PROCESSED_DIR / "panel.csv").exists(), reason="chưa dựng data/processed")


def test_bundled_geojson_has_all_twelve_countries_with_iso3_ids_and_is_small():
    ids = set(world_ids())
    assert set(settings()["countries"]) <= ids
    assert len(ids) == len(world_ids())  # mã không trùng
    assert os.path.getsize(ASSET) < 400_000  # nhẹ: đóng gói trong repo
    assert (ASSET.parent / "README.md").read_text(encoding="utf-8").lower().count("public domain") >= 1  # ghi nguồn và giấy phép


def test_geojson_geometry_is_valid_lon_lat():
    for f in world_geojson()["features"]:
        flat = np.array(json.dumps(f["geometry"]["coordinates"]).replace("[", " ").replace("]", " ").replace(",", " ").split(), dtype=float)
        lon, lat = flat[0::2], flat[1::2]
        assert lon.min() >= -180 and lon.max() <= 180 and lat.min() >= -90 and lat.max() <= 90, f["id"]


def test_map_uses_no_geo_subplot_so_plotly_never_fetches_topojson_from_the_cdn():
    """plotly.js tải cdn.plot.ly/un/world_110m.json cho mọi ô `geo` (kể cả khi tắt hết lớp nền): bản đồ phải dùng trục thường."""
    codes = list(settings()["countries"])
    fig = choropleth_fig(pd.Series(np.linspace(-4, 4, len(codes)), index=codes), {c: c for c in codes}, "2008-10", "z")
    assert not any("geo" in t.type or t.type == "choropleth" for t in fig.data)
    assert fig.layout.geo.visible is None  # không có ô geo nào được cấu hình


def test_choropleth_colours_clip_at_the_shared_scale_and_mark_onset_and_selection():
    codes = list(settings()["countries"])
    vals = pd.Series(np.linspace(-4, 4, len(codes)), index=codes)
    fig = choropleth_fig(vals, {c: c for c in codes}, "2008-10", "z", onset=["IDN"], selected="THA")
    overlay = next(t for t in fig.data if t.customdata is not None)
    assert list(overlay.customdata[:, 0]) == codes  # nhấp một nước trả về đúng mã ISO-3
    fills = [t for t in fig.data if t.fill == "toself" and t.showlegend is False][1:]  # bỏ trace nền xám
    assert len(fills) == len(codes)
    assert fills[0].fillcolor != fills[-1].fillcolor  # đầu thang khác cuối thang
    legend = {t.name: t.line.color for t in fig.data if t.name}
    assert set(legend) == {"khởi phát khủng hoảng 3σ trong tháng này", "quốc gia đang chọn"}
    cb = next(t for t in fig.data if t.marker is not None and t.marker.showscale)
    assert (cb.marker.cmin, cb.marker.cmax) == (-3, 3)  # cùng thang ±3 với các heatmap


def test_projection_and_centroids_land_inside_each_country():
    from crisis_atlas.viz.worldmap import _centroids, _paths

    for c in settings()["countries"]:
        x, y = _paths()[c]
        cx, cy = _centroids()[c]
        assert np.nanmin(x) <= cx <= np.nanmax(x) and np.nanmin(y) <= cy <= np.nanmax(y), c


def test_country_click_sets_shared_country_only(monkeypatch):
    state = {"country": "THA", "time_range": ("1995-01", "2024-12")}
    import streamlit as st

    monkeypatch.setattr(st, "session_state", state)
    ev = {"selection": {"points": [{"customdata": ["BRA", "2008-10", "Brazil", "1.2", ""]}]}}
    assert ui.apply_country_click(ev, "m2_map") is True
    assert state["country"] == "BRA" and state["time_range"] == ("1995-01", "2024-12")
    assert ui.apply_country_click(ev, "m2_map") is False  # cùng một cú nhấp không áp dụng hai lần
    assert ui.apply_country_click({"selection": {"points": [{"customdata": ["VNM", "x"]}]}}, "m2_map") is False  # ngoài 12 nước


@needs_data
def test_module2_page_has_map_driven_by_shared_range_and_country():
    at = AppTest.from_file(str(ROOT / "app/pages/2_Exposure_Matrix.py"), default_timeout=300)
    at.session_state["time_range"], at.session_state["country"] = ("2008-01", "2008-12"), "IND"
    at.run()
    assert not at.exception
    sub = [s.value for s in at.subheader]
    assert any(s.startswith("Bản đồ 2008-12") for s in sub)  # mặc định tháng cuối của khoảng
    at.select_slider(key="_m2_map_widget").set_value("2008-10").run()
    assert not at.exception and any(s.startswith("Bản đồ 2008-10") for s in [s.value for s in at.subheader])
    at.selectbox(key="m2_map_qty").set_value("emp").run()
    assert not at.exception and any("EMP" in s.value for s in at.subheader)
