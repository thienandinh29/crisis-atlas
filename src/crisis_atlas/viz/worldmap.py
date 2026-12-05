"""Bản đồ choropleth 12 nước theo mã ISO-3, chạy HOÀN TOÀN offline.

Vì sao không dùng go.Choropleth/Scattergeo: dù đã tắt mọi lớp nền, ô bản đồ `geo` của plotly.js vẫn tải
https://cdn.plot.ly/un/world_110m.json trước khi vẽ (đã kiểm bằng cách liệt kê request của trang), nên mất mạng là không có bản đồ.
Ở đây ranh giới lấy từ viz/assets/world_110m.geojson (Natural Earth, xem README ở đó) và được vẽ thành đa giác trên trục x–y thường
(phép chiếu Miller), nên không có request nào ra ngoài.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.colors import sample_colorscale

from .colors import ACCENT, BG, DIVERGING, TEXT, TEXT_MUTED, THRESHOLD, Z_RANGE, hsl, style

ASSET = Path(__file__).parent / "assets" / "world_110m.geojson"
OTHER_LAND = hsl(0, 0, 90)     # nước ngoài 12 nước: xám rất nhạt, chỉ làm nền địa lý
BORDER = hsl(0, 0, 100)        # đường biên trắng mảnh
LAT_RANGE = (-58.0, 80.0)      # cắt Nam Cực


def miller(lon: np.ndarray, lat: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Phép chiếu Miller (đơn vị độ để giữ cỡ trục quen thuộc): ít méo ở vĩ độ cao hơn kinh–vĩ tuyến thẳng."""
    phi = np.radians(np.clip(lat, -85, 85))
    return lon, np.degrees(1.25 * np.log(np.tan(np.pi / 4 + 0.4 * phi)))


@lru_cache
def world_geojson() -> dict:
    return json.loads(ASSET.read_text(encoding="utf-8"))


def world_ids() -> list[str]:
    return [f["id"] for f in world_geojson()["features"]]


def _rings(feature: dict) -> list[np.ndarray]:
    """Các vòng ngoài của một nước (mảng n × 2 theo lon, lat); bỏ lỗ thủng (ít, không ảnh hưởng ở tỷ lệ 1:110m)."""
    g = feature["geometry"]
    polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    return [np.asarray(p[0], dtype=float) for p in polys]


@lru_cache
def _paths() -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """Mỗi nước: (x, y) đã chiếu, các vòng cách nhau bằng NaN để vẽ một đường duy nhất."""
    out = {}
    for f in world_geojson()["features"]:
        xs, ys = [], []
        for r in _rings(f):
            x, y = miller(r[:, 0], r[:, 1])
            xs += [x, [np.nan]]
            ys += [y, [np.nan]]
        out[f["id"]] = (np.concatenate(xs), np.concatenate(ys))
    return out


@lru_cache
def _centroids() -> dict[str, tuple[float, float]]:
    """Tâm của vòng lớn nhất mỗi nước (theo diện tích trên mặt phẳng đã chiếu), để đặt chữ mã nước và điểm bấm."""
    out = {}
    for f in world_geojson()["features"]:
        best, best_a, best_c = None, -1.0, (0.0, 0.0)
        for r in _rings(f):
            x, y = miller(r[:, 0], r[:, 1])
            cross = x[:-1] * y[1:] - x[1:] * y[:-1]
            a = cross.sum() / 2
            if abs(a) > best_a and abs(a) > 1e-9:
                best_a = abs(a)
                best_c = (float(((x[:-1] + x[1:]) * cross).sum() / (6 * a)), float(((y[:-1] + y[1:]) * cross).sum() / (6 * a)))
                best = r
        out[f["id"]] = best_c if best is not None else (float(np.mean(_rings(f)[0][:, 0])), float(np.mean(_rings(f)[0][:, 1])))
    return out


def _fill(v: float) -> str:
    return sample_colorscale(DIVERGING, [(float(np.clip(v, -Z_RANGE, Z_RANGE)) + Z_RANGE) / (2 * Z_RANGE)])[0]


def _line_trace(codes: list[str], color: str, width: float, name: str, showlegend: bool = True) -> go.Scatter:
    xs, ys = [], []
    for c in codes:
        x, y = _paths()[c]
        xs.append(x)
        ys.append(y)
    return go.Scatter(x=np.concatenate(xs) if xs else [None], y=np.concatenate(ys) if ys else [None], mode="lines",
                      line=dict(color=color, width=width), name=name, hoverinfo="skip", showlegend=showlegend)


def choropleth_fig(values: pd.Series, names: dict[str, str], month: str, colorbar_title: str, hover_extra: pd.Series | None = None,
                   onset: list[str] | None = None, selected: str | None = None, customdata_month: str | None = None) -> go.Figure:
    """values: z (hoặc EMP/ngưỡng) theo mã ISO-3 của 12 nước tại một tháng. Viền đỏ sẫm = khởi phát trong tháng; viền xanh = nước đang chọn."""
    iso = list(values.index)
    others = [c for c in world_ids() if c not in iso]
    hover = hover_extra if hover_extra is not None else pd.Series("", index=values.index)
    fig = go.Figure()
    # nền: mọi nước ngoài 12 nước trong MỘT đường đa giác (nhẹ), không tương tác
    xs = np.concatenate([_paths()[c][0] for c in others])
    ys = np.concatenate([_paths()[c][1] for c in others])
    fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", fill="toself", fillcolor=OTHER_LAND, line=dict(color=BORDER, width=0.5),
                             hoverinfo="skip", showlegend=False))
    for c in iso:  # 12 nước, mỗi nước một màu theo giá trị
        x, y = _paths()[c]
        fig.add_trace(go.Scatter(x=x, y=y, mode="lines", fill="toself", fillcolor=_fill(values[c]), line=dict(color=BORDER, width=0.8),
                                 hoverinfo="skip", showlegend=False))
    fig.add_trace(_line_trace([c for c in (onset or []) if c in iso], THRESHOLD, 3.5, "khởi phát khủng hoảng 3σ trong tháng này"))
    # không có nước nào được chọn (vd. nhiệm vụ US1) thì không hiện mục chú giải rỗng
    fig.add_trace(_line_trace([selected] if selected in iso else [], ACCENT, 3.0, "quốc gia đang chọn",
                              showlegend=selected is not None))
    cx = np.array([_centroids()[c][0] for c in iso])
    cy = np.array([_centroids()[c][1] for c in iso])
    # chữ mã nước (nhãn trực tiếp), cùng màu chữ tối; ở nước có màu đậm dùng chữ trắng để đọc được
    dark = values.abs().to_numpy() > 2.2
    fig.add_trace(go.Scatter(x=cx, y=cy, mode="text", text=iso, textfont=dict(size=11, color=[(BG if d else TEXT) for d in dark]),
                             hoverinfo="skip", showlegend=False))
    # điểm bấm vô hình ở tâm mỗi nước: hover và chọn (customdata[0] = mã nước)
    fig.add_trace(go.Scatter(
        x=cx, y=cy, mode="markers", marker=dict(size=26, opacity=0), showlegend=False,
        customdata=np.column_stack([iso, [customdata_month or month] * len(iso), [names[c] for c in iso], values.round(2).astype(str),
                                    hover.to_numpy()]),
        hovertemplate="<b>%{customdata[2]}</b> · " + month + "<br>giá trị: %{customdata[3]}%{customdata[4]}<extra></extra>",
        selected=dict(marker=dict(opacity=0)), unselected=dict(marker=dict(opacity=0))))
    # thang màu: một trace giả mang thanh màu (đa giác tự tô nên không có thanh màu riêng)
    fig.add_trace(go.Scatter(x=[None], y=[None], mode="markers", showlegend=False, hoverinfo="skip",
                             marker=dict(color=[0], colorscale=DIVERGING, cmin=-Z_RANGE, cmax=Z_RANGE, showscale=True,
                                         colorbar=dict(title=dict(text=colorbar_title, font=dict(color=TEXT_MUTED)), len=0.7,
                                                       thickness=14, tickvals=[-3, -2, -1, 0, 1, 2, 3],
                                                       tickfont=dict(color=TEXT_MUTED)))))
    _, y0 = miller(np.array([0.0]), np.array([LAT_RANGE[0]]))
    _, y1 = miller(np.array([0.0]), np.array([LAT_RANGE[1]]))
    fig.update_xaxes(visible=False, range=[-170, 180], constrain="domain")
    fig.update_yaxes(visible=False, range=[float(y0[0]), float(y1[0])], scaleanchor="x", scaleratio=1)
    fig.update_layout(height=430, margin=dict(l=0, r=0, t=10, b=0), clickmode="event+select", dragmode=False,  # dragmode select/lasso làm Streamlit tắt chọn bằng cú bấm
                      hovermode="closest",
                      legend=dict(orientation="h", yanchor="bottom", y=-0.02, x=0))
    return style(fig)
