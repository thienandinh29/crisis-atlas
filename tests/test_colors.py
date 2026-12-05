"""Bảng màu: in xám vẫn tách được 4 pha, thang phân kỳ đối xứng về độ sáng, không còn màu viết cứng ngoài colors.py."""

import importlib.util
import re
from itertools import combinations

import numpy as np
import plotly.graph_objects as go

from crisis_atlas.config import ROOT
from crisis_atlas.viz import colors as C


def _palette_module():
    spec = importlib.util.spec_from_file_location("check_palette", ROOT / "scripts" / "check_palette.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_hsl_conversion():
    assert C.hsl(0, 0, 100) == "#ffffff"
    assert C.hsl(0, 0, 0) == "#000000"
    assert C.hsl(0, 100, 50) == "#ff0000"
    assert C.hsl(240, 100, 50, 0.5) == "rgba(0,0,255,0.5)"


def test_phase_colors_differ_in_lightness_enough_for_grayscale_print():
    cp = _palette_module()
    L = cp.lab(np.array([cp.hex_to_rgb(C.PHASE_COLORS[p]) for p in C.PHASE_ORDER]))[:, 0]
    assert min(abs(L[i] - L[j]) for i, j in combinations(range(4), 2)) >= cp.MIN_DL
    assert len({C.PHASE_SYMBOLS[p] for p in C.PHASE_ORDER}) == 4  # mã hóa dự phòng bằng hình dạng


def test_phase_colors_stay_apart_for_colour_blind_viewers():
    cp = _palette_module()
    rgb = np.array([cp.hex_to_rgb(C.PHASE_COLORS[p]) for p in C.PHASE_ORDER])
    for kind in ("protanopia", "deuteranopia", "tritanopia"):
        lab = cp.lab(cp.simulate(rgb, kind))
        assert min(np.linalg.norm(lab[i] - lab[j]) for i, j in combinations(range(4), 2)) > 20, kind


def test_diverging_scale_is_symmetric_in_perceived_lightness():
    cp = _palette_module()
    L = cp.lab(np.array([cp.hex_to_rgb(c) for _, c in C.DIVERGING]))[:, 0]
    assert np.allclose(L, L[::-1], atol=2.0)
    assert L.argmax() == len(L) // 2  # điểm giữa (z = 0) sáng nhất


def test_every_channel_has_its_own_dash_for_grayscale_print():
    assert len(set(C.CHANNEL_DASH.values())) == len(C.CHANNEL_KEYS)


def test_style_sets_dark_text_on_white_regardless_of_streamlit_theme():
    fig = C.style(go.Figure(go.Scatter(x=[0, 1], y=[0, 1])))
    assert fig.layout.paper_bgcolor == C.BG and fig.layout.plot_bgcolor == C.BG
    assert fig.layout.font.color == C.TEXT


def test_no_hard_coded_colors_outside_colors_module():
    """Mọi màu đi qua colors.py (trừ 'trong suốt' và biểu đồ 'trước' cố ý dùng mặc định)."""
    pattern = re.compile(r"#[0-9A-Fa-f]{6}\b|rgba\((?!0,0,0,0\))[0-9, .]+\)")
    offenders = []
    for p in list((ROOT / "src" / "crisis_atlas" / "viz").glob("*.py")) + list((ROOT / "app").rglob("*.py")):
        if p.name == "colors.py":
            continue
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if pattern.search(line):
                offenders.append(f"{p.name}:{n}")
    assert not offenders, offenders


def test_style_does_not_add_colorbars_to_traces_without_a_colour_scale():
    fig = C.style(go.Figure([go.Scatter(x=[0, 1], y=[0, 1], marker=dict(color=["#000000", "#ffffff"])),
                             go.Heatmap(z=[[1, 2]], colorscale=C.DIVERGING)]))
    assert "colorbar" not in fig.data[0].to_plotly_json().get("marker", {})
    assert fig.data[1].colorbar.tickfont.color == C.TEXT_MUTED
