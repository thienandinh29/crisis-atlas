"""Nhãn trực tiếp ở đầu cuối đường (thay cho chú giải tách rời), có giãn cách để các nhãn không chồng lên nhau."""

from __future__ import annotations

import math

import plotly.graph_objects as go


def spread(ys: list[float], min_gap: float) -> list[float]:
    """Dời các giá trị y tối thiểu để mọi cặp cách nhau ít nhất min_gap, giữ thứ tự và tâm của nhóm."""
    order = sorted(range(len(ys)), key=lambda i: ys[i])
    pos = [ys[i] for i in order]
    for k in range(1, len(pos)):
        pos[k] = max(pos[k], pos[k - 1] + min_gap)
    shift = (sum(ys) - sum(pos)) / len(pos) if pos else 0.0  # kéo cả nhóm về lại tâm ban đầu
    out = [0.0] * len(ys)
    for k, i in enumerate(order):
        out[i] = pos[k] + shift
    return out


def end_labels(fig: go.Figure, items: list[tuple[str, float, str]], x: float, y_span: float, *, row: int | None = None,
               col: int | None = None, gap_frac: float = 0.075, size: int = 11) -> go.Figure:
    """items: (chữ, y ở đầu cuối đường, màu). Nhãn đặt ngay bên phải x, cùng màu với đường."""
    items = [(t, y, c) for t, y, c in items if y is not None and not math.isnan(y)]
    if not items:
        return fig
    ys = spread([y for _, y, _ in items], gap_frac * y_span)
    for (text, _, color), y in zip(items, ys, strict=True):
        kw = {"row": row, "col": col} if row is not None else {}
        fig.add_annotation(x=x, y=y, text=text, showarrow=False, xanchor="left", xshift=4, font=dict(color=color, size=size),
                           **kw)
    return fig
