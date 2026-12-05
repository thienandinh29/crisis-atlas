"""Hạng mục 3: trạng thái dữ liệu theo nước × biến × năm và danh mục biến."""

import pytest

from crisis_atlas.config import RAW_DIR, settings
from crisis_atlas.viz import catalog

needs_raw = pytest.mark.skipif(not (RAW_DIR / "imf_fx_eop.csv").exists(), reason="chưa tải data/raw")


def test_first_used_year_follows_publication_lag():
    from crisis_atlas.analysis.missing import first_used_year

    assert first_used_year(12) == 1993  # 12/1993 + 12 = 12/1994 <= 1995-01
    assert first_used_year(18) == 1992  # 12/1992 + 18 = 06/1994 <= 1995-01


@needs_raw
def test_core_countries_have_no_truly_missing_cells_and_substitutes_match_panel_rules():
    from crisis_atlas.analysis.missing import status_table

    st = status_table()
    assert set(st.country) == set(settings()["countries"])
    assert (st.status != "thiếu thật").all()
    sub = st[st.status == "thay bằng nguồn khác"]
    assert set(sub[sub["var"] == "inflation"].country) == {"ARG"}
    assert {"KOR", "MYS", "CHL"} <= set(sub[sub["var"] == "st_ext_debt_to_reserves"].country)


@needs_raw
def test_not_yet_published_only_at_the_end_of_the_window():
    from crisis_atlas.analysis.missing import status_table

    st = status_table()
    end = int(settings()["period"]["end"][:4])
    assert st[st.status == "chưa công bố"].year.min() >= end - 1


@needs_raw
def test_illustrative_vietnam_shows_real_gaps():
    from crisis_atlas.analysis.missing import status_table

    assert (status_table(["VNM"]).status == "thiếu thật").sum() > 0


def test_catalog_rows_are_complete_and_types_are_from_the_rubric_list():
    allowed = {"Định danh", "Thứ tự", "Khoảng", "Tỉ lệ", "Thời gian", "Không gian"}
    for row in catalog.VARIABLES:
        assert len(row) == len(catalog.COLUMNS) and all(row)
        kinds = {k.strip().split(" (")[0] for k in row[2].split(";")}
        assert kinds <= allowed, row
    kinds_all = {k.strip().split(" (")[0] for r in catalog.VARIABLES for k in r[2].split(";")}
    assert kinds_all == allowed  # đủ cả sáu kiểu


def test_pipeline_diagram_uses_palette_colours():
    dot = catalog.pipeline_dot()
    assert "@" not in dot and "digraph" in dot
