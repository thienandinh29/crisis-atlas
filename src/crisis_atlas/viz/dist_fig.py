"""Hình phân phối (hạng mục 4) và bất định (hạng mục 5) cho trang "Phân phối & bất định". Chỉ đọc dữ liệu đã dựng."""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from .colors import ACCENT, GHOST, PHASE_COLORS, TEXT, TEXT_MUTED, THRESHOLD, hsl, style

CAL_SHADE = hsl(0, 0, 40)    # tháng trong giai đoạn hiệu chỉnh 1995–2005 (tối hơn: phần quyết định ngưỡng)
REST_SHADE = hsl(0, 0, 78)   # tháng 2006–2024
NBINS = 60


def emp_range(lab: pd.DataFrame) -> tuple[float, float]:
    """Trục chung cho 12 nước: phân vị 0,5–99,5 của toàn bộ EMP (giá trị ngoài được dồn vào cột ở mép)."""
    lo, hi = np.nanpercentile(lab.emp, [0.5, 99.5])
    return float(lo), float(hi)


def emp_small_multiples(lab: pd.DataFrame, params: pd.DataFrame, n_eps: pd.Series, names: dict[str, str],
                        countries: list[str], cal_end: str) -> go.Figure:
    """12 histogram EMP (cùng trục x và y), xếp chồng tháng hiệu chỉnh / sau đó; vạch trung bình, 2σ, 3σ."""
    lo, hi = emp_range(lab)
    width = (hi - lo) / NBINS
    ncol = 4
    nrow = int(np.ceil(len(countries) / ncol))
    p3 = params[params.k == 3.0].set_index("country")
    p2 = params[params.k == 2.0].set_index("country")
    titles = [f"{names[c]}: 3σ = {p3.at[c, 'threshold']:.2f} · {int(n_eps.get(c, 0))} đợt" for c in countries]
    fig = make_subplots(rows=nrow, cols=ncol, subplot_titles=titles, shared_xaxes=True, shared_yaxes=True,
                        horizontal_spacing=0.025, vertical_spacing=0.09)
    cal = pd.Timestamp(cal_end + "-01")
    # Đếm sẵn bằng numpy rồi vẽ cột chồng: histogram của Plotly với trục y dùng chung không tự co giãn được (kẹt ở −1…4)
    edges = np.linspace(lo, hi, NBINS + 1)
    mids = (edges[:-1] + edges[1:]) / 2
    ymax = 0
    for i, c in enumerate(countries):
        r, k = i // ncol + 1, i % ncol + 1
        d = lab[lab.country == c]
        x = d.emp.clip(lo, hi).to_numpy()
        total = np.zeros(NBINS)
        for part, color, name in ((d.date <= cal, CAL_SHADE, "1995–2005 (giai đoạn hiệu chỉnh)"),
                                  (d.date > cal, REST_SHADE, "2006–2024")):
            cnt, _ = np.histogram(x[part.to_numpy()], bins=edges)
            total += cnt
            fig.add_trace(go.Bar(x=mids, y=cnt, width=width, marker=dict(color=color, line=dict(width=0)), name=name,
                                 legendgroup=name, showlegend=(i == 0),
                                 hovertemplate=f"{names[c]}<br>EMP ≈ %{{x:.2f}}<br>%{{y}} tháng<extra>{name}</extra>"),
                          row=r, col=k)
        ymax = max(ymax, total.max())
        for val, dash, color, lab_txt in ((p3.at[c, "emp_mean"], "dot", TEXT, "TB"),
                                          (p2.at[c, "threshold"], "dash", THRESHOLD, "2σ"),
                                          (p3.at[c, "threshold"], "solid", THRESHOLD, "3σ")):
            if lo <= val <= hi:
                # chỉ truyền tham số chú thích khi có chữ (không thì Plotly tự chèn "new text"); nhãn chỉ ở ô đầu
                lbl = dict(annotation_text=lab_txt, annotation_position="top right",
                           annotation_font=dict(size=10, color=color)) if i == 0 else {}
                fig.add_vline(x=val, line_dash=dash, line_color=color, line_width=1.5, row=r, col=k, **lbl)
            elif val > hi:  # ngưỡng nằm ngoài trục chung: chỉ ra mép phải thay vì để trống (người xem không nghĩ là thiếu)
                fig.add_annotation(x=hi, y=1 if lab_txt == "3σ" else 0.86, yref=f"y{i + 1 if i else ''} domain", xref=f"x{i + 1 if i else ''}",
                                   text=f"{lab_txt} = {val:.2f} →", showarrow=False, xanchor="right", yanchor="top",
                                   font=dict(size=10, color=color))
    fig.update_layout(barmode="stack", bargap=0, height=230 * nrow + 90, margin=dict(l=10, r=10, t=70, b=10),
                      legend=dict(orientation="h", yanchor="bottom", y=1.04, x=0))
    fig.update_xaxes(range=[lo, hi], tickformat=".1f")
    fig.update_yaxes(range=[0, ymax * 1.12])
    fig.update_xaxes(title_text="EMP (tháng)", row=nrow)
    fig.update_yaxes(title_text="số tháng", col=1)
    for a in fig.layout.annotations[:len(countries)]:
        a.font.size = 11
    return style(fig)


def lift_box(rows: pd.DataFrame, mode: str) -> go.Figure:
    """Box + điểm: Lift ở tháng tiền khủng hoảng và tháng bình thường cho từng không gian B, C, D (một chế độ)."""
    d = rows[rows["mode"] == mode]
    fig = go.Figure()
    for phase, color, name in (("normal", GHOST, "Bình thường"), ("pre", PHASE_COLORS["pre"], "Tiền khủng hoảng (12 tháng)")):
        g = d[d.phase == phase]
        fig.add_trace(go.Box(x=g.space, y=g.lift, name=name, marker=dict(color=color, size=3, opacity=0.35),
                             line=dict(color=TEXT if phase == "normal" else PHASE_COLORS["pre"], width=1.5),
                             fillcolor="rgba(0,0,0,0)", boxpoints="all", jitter=0.45, pointpos=0, boxmean=True,
                             offsetgroup=phase, hovertemplate=f"{name}<br>%{{x}}: Lift %{{y:.2f}}<extra></extra>"))
    fig.add_hline(y=1, line_dash="dash", line_color=ACCENT, annotation_text="Lift = 1 (bằng tỷ lệ nền)",
                  annotation_position="top right", annotation_font=dict(color=ACCENT, size=11))
    fig.update_layout(boxmode="group", height=420, margin=dict(l=10, r=10, t=40, b=10),
                      legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0))
    fig.update_xaxes(title_text="Không gian đặc trưng", categoryorder="array", categoryarray=["B", "C", "D"])
    fig.update_yaxes(title_text="Neighborhood Lift (trung bình qua k = 10, 20, 30, 50)", title_font=dict(color=TEXT_MUTED))
    return style(fig)
