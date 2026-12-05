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


# ---------------------------------------------------------------- hạng mục 5: bất định

FOREST_PAIRS = ["C − B", "D − B", "D − C"]
MODE_VI = {"historical": "historical", "blind": "blind"}
CLUSTER_VI = {"ep_cluster": "cụm theo đợt", "wave_cluster": "cụm theo làn sóng"}
BORDERLINE = 0.01  # khoảng cách tối thiểu từ cận khoảng tin cậy tới 0 để coi là "không chứa 0" một cách rõ ràng


def forest_rows(boot: pd.DataFrame, rule: str, label: str = "3s") -> pd.DataFrame:
    """Các dòng của forest plot: cặp × chế độ × kiểu cụm, theo quy tắc và ngưỡng đã chọn (strict = False)."""
    b = boot[(boot.rule == rule) & (boot.label == label) & (~boot.strict) & boot.pair.isin(FOREST_PAIRS)].copy()
    b["order"] = b.pair.map(FOREST_PAIRS.index) * 10 + b["mode"].map({"historical": 0, "blind": 5}) + \
        b.cluster.map({"ep_cluster": 0, "wave_cluster": 1})
    b["row"] = b.pair + " · " + b["mode"].map(MODE_VI) + " · " + b.cluster.map(CLUSTER_VI)
    b["excludes_zero"] = (b.ci_lo > 0) | (b.ci_hi < 0)
    # khoảng chỉ vừa lọt khỏi 0 (cận gần 0 hơn BORDERLINE) thì với 2.000 lần lấy mẫu kết luận chưa vững: tách riêng
    b["borderline"] = b.excludes_zero & (np.minimum(b.ci_lo.abs(), b.ci_hi.abs()) < BORDERLINE)
    b["status"] = np.where(b.borderline, "sát 0", np.where(b.excludes_zero, "không chứa 0", "chứa 0"))
    return b.sort_values("order").reset_index(drop=True)


def forest_fig(rows: pd.DataFrame) -> go.Figure:
    """Điểm = hiệu ước lượng, thanh = khoảng 95% bootstrap theo cụm; khoảng không chứa 0 tô màu nhấn, chứa 0 tô xám."""
    fig = go.Figure()
    for status, color, name, symbol in (("chứa 0", TEXT_MUTED, "khoảng chứa 0 (chưa thấy khác biệt đáng tin)", "diamond"),
                                        ("không chứa 0", ACCENT, "khoảng không chứa 0", "diamond"),
                                        ("sát 0", ACCENT, "cận trong 0,01 quanh 0 (chưa vững)", "diamond-open")):
        g = rows[rows.status == status]
        if g.empty:
            continue
        fig.add_trace(go.Scatter(
            x=g.diff_point, y=g.row, mode="markers", name=name, marker=dict(size=10, color=color, symbol=symbol,
                                                                          line=dict(width=2, color=color)),
            error_x=dict(type="data", symmetric=False, array=g.ci_hi - g.diff_point, arrayminus=g.diff_point - g.ci_lo,
                         color=color, thickness=2, width=4),
            customdata=np.column_stack([g.ci_lo, g.ci_hi, g.share_positive, g.n_clusters_pre]),
            hovertemplate="%{y}<br>hiệu = %{x:+.2f}<br>khoảng 95%: [%{customdata[0]:+.2f}, %{customdata[1]:+.2f}]"
                          "<br>tỷ lệ mẫu bootstrap > 0: %{customdata[2]:.0%}<br>số cụm tiền khủng hoảng: %{customdata[3]}<extra></extra>"))
    for _, r in rows.iterrows():  # ghi khoảng ngay bên phải (nhãn trực tiếp, không cần di chuột)
        fig.add_annotation(x=1.0, xref="paper", y=r.row, text=f"[{r.ci_lo:+.2f}, {r.ci_hi:+.2f}]", showarrow=False,
                           xanchor="left", font=dict(size=11, color=ACCENT if r.excludes_zero else TEXT_MUTED))
    fig.add_vline(x=0, line_color=THRESHOLD, line_width=2.5)  # vạch 0 nổi bật: mốc để đọc mọi khoảng
    for k in range(1, len(FOREST_PAIRS)):  # đường phân nhóm giữa các cặp
        fig.add_hline(y=4 * k - 0.5, line_color=hsl(0, 0, 85), line_width=1)
    fig.update_yaxes(autorange="reversed", categoryorder="array", categoryarray=list(rows.row))
    fig.update_xaxes(title_text="Hiệu Lift (tiền khủng hoảng − bình thường) giữa hai không gian", zeroline=False)
    fig.update_layout(height=34 * len(rows) + 120, margin=dict(l=10, r=120, t=40, b=10),
                      legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0))
    return style(fig)


def lift_over_k_fig(ss_c: pd.DataFrame, current: pd.Timestamp | None, min_neighbors: int) -> go.Figure:
    """Lift theo tháng của một nước: đường = k mặc định, dải = khoảng qua k = 10..50; ẩn tháng không đủ láng giềng."""
    d = ss_c.sort_values("date").copy()
    ok = d.lift.notna() & (d.n_cand >= min_neighbors)
    d.loc[~ok, ["lift", "lift_lo", "lift_hi"]] = np.nan  # không vẽ: không đủ láng giềng tối thiểu (hoặc chưa tính)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=list(d.date) + list(d.date[::-1]), y=list(d.lift_hi) + list(d.lift_lo[::-1]),
                             fill="toself", fillcolor=hsl(205, 100, 35, 0.15), line=dict(width=0), hoverinfo="skip",
                             name="khoảng qua k = 10–50", connectgaps=False))
    fig.add_trace(go.Scatter(x=d.date, y=d.lift, mode="lines", line=dict(color=ACCENT, width=1.6), name="Lift (k = 20)",
                             customdata=np.column_stack([d.lift_lo, d.lift_hi]),
                             hovertemplate="%{x|%Y-%m}<br>Lift %{y:.2f} (k: %{customdata[0]:.2f}–%{customdata[1]:.2f})<extra></extra>"))
    if current is not None:
        r = d[d.date == current]
        if len(r) and pd.notna(r.lift.iloc[0]):
            fig.add_trace(go.Scatter(
                x=r.date, y=r.lift, mode="markers", name="tháng đang xem", marker=dict(size=10, color=TEXT),
                error_y=dict(type="data", symmetric=False, array=r.lift_hi - r.lift, arrayminus=r.lift - r.lift_lo,
                             color=TEXT, thickness=2, width=6), hoverinfo="skip"))
    fig.add_hline(y=1, line_dash="dash", line_color=TEXT_MUTED, annotation_text="1 = tỷ lệ nền", annotation_position="top left",
                  annotation_font=dict(size=10, color=TEXT_MUTED))
    fig.update_yaxes(title_text="Neighborhood Lift", rangemode="tozero")
    fig.update_layout(height=260, margin=dict(l=10, r=10, t=30, b=10), legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0))
    return style(fig)
