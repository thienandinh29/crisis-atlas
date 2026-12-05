"""Hình cho trang "Dữ liệu & dữ liệu thiếu": độ phủ nước × biến (coverage_long.csv) và trạng thái biến × năm (data/raw)."""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go

from crisis_atlas.analysis.missing import STATUSES

from .colors import (  # style() giữ màu chữ đã đặt sẵn của từng chú thích
    BG,
    COVERAGE_SCALE,
    MISSING_COLORS,
    TEXT,
    style,
)

# Biến trong coverage_long.csv được vẽ (bỏ chuỗi toàn cầu và chuỗi chỉ để đối chiếu), theo thứ tự nhóm
COVERAGE_VARS = [
    ("imf_fx_eop", "Tỷ giá cuối kỳ (IMF, tháng)"),
    ("imf_reserves_usd", "Dự trữ (IMF, tháng)"),
    ("gpr_country", "GPR riêng từng nước (tháng)"),
    ("wdi_st_debt_to_reserves", "Nợ NH / dự trữ (WDI)"),
    ("bis_st_claims_usd", "Yêu cầu NH ≤ 1 năm (BIS)"),
    ("st_debt_final", "Nợ NH / dự trữ: dùng cuối"),
    ("wdi_fuel_imports_pct", "Nhiên liệu % nhập khẩu (WDI)"),
    ("wdi_fuel_exports_pct", "Nhiên liệu % xuất khẩu (WDI)"),
    ("kaopen", "Chinn–Ito"),
    ("wdi_credit_private_gdp", "Tín dụng tư nhân / GDP (WDI)"),
    ("wdi_inflation", "Lạm phát CPI (WDI)"),
    ("wdi_inflation_deflator", "Lạm phát deflator (WDI)"),
    ("inflation_final", "Lạm phát: dùng cuối"),
    ("wdi_current_account", "Vãng lai / GDP (WDI)"),
    ("wdi_reserves_months_imports", "Dự trữ, tháng nhập khẩu (WDI)"),
]


def coverage_matrix(cov: pd.DataFrame, countries: list[str]) -> pd.DataFrame:
    """% độ phủ trong cửa sổ, hàng = biến, cột = nước."""
    keep = dict(COVERAGE_VARS)
    c = cov[cov.variable.isin(keep) & cov.country.isin(countries)]
    m = c.pivot(index="variable", columns="country", values="pct").reindex(index=list(keep), columns=countries)
    m.index = [keep[v] for v in m.index]
    return m


def coverage_fig(m: pd.DataFrame, names: dict[str, str]) -> go.Figure:
    """Heatmap độ phủ: 100% gần trắng, càng thiếu càng tối; ô dưới 100% ghi số trực tiếp."""
    z = m.to_numpy(dtype=float)
    xs = [names.get(c, c) for c in m.columns]
    fig = go.Figure(go.Heatmap(
        z=z, x=xs, y=list(m.index), zmin=0, zmax=100, colorscale=COVERAGE_SCALE,
        hovertemplate="%{y}<br>%{x}: %{z:.1f}% số kỳ có dữ liệu<extra></extra>",
        colorbar=dict(title="% có dữ liệu", tickvals=[0, 50, 90, 100], len=0.8), xgap=1, ygap=1))
    # ghi số trực tiếp chỉ ở ô dưới 100% (ô đủ không cần mực); chữ trắng trên ô tối, chữ tối trên ô sáng
    for i, row in enumerate(m.index):
        for j, x in enumerate(xs):
            v = z[i, j]
            if np.isnan(v) or v >= 99.95:
                continue
            fig.add_annotation(x=x, y=row, text=f"{v:.0f}%", showarrow=False,
                               font=dict(size=11, color=BG if v < 60 else TEXT))
    fig.update_yaxes(autorange="reversed")
    fig.update_layout(height=34 * len(m) + 90, margin=dict(l=10, r=10, t=10, b=10))
    style(fig)
    fig.update_yaxes(showgrid=False)
    return fig


def status_fig(st: pd.DataFrame) -> go.Figure:
    """Biến × năm, 4 trạng thái (một nước). Màu khác nhau chủ yếu về độ sáng; chú giải ngang phía trên."""
    labels = list(dict.fromkeys(st.sort_values(["group", "label"]).label))
    years = sorted(st.year.unique())
    code = {s: i for i, s in enumerate(STATUSES)}
    piv = st.assign(c=st.status.map(code)).pivot(index="label", columns="year", values="c").reindex(index=labels, columns=years)
    n = len(STATUSES)
    scale = []
    for i, s in enumerate(STATUSES):  # thang rời rạc: mỗi trạng thái một khoảng bằng nhau
        scale += [[i / n, MISSING_COLORS[s]], [(i + 1) / n, MISSING_COLORS[s]]]
    txt = piv.apply(lambda col: col.map(lambda v: "" if pd.isna(v) else STATUSES[int(v)]))
    fig = go.Figure(go.Heatmap(
        z=piv.to_numpy(dtype=float) + 0.5, x=years, y=labels, zmin=0, zmax=n, colorscale=scale, showscale=False,
        customdata=txt.to_numpy(), hovertemplate="%{y}<br>năm %{x}: %{customdata}<extra></extra>", xgap=1, ygap=2))
    for s in STATUSES:  # chú giải: ô vuông đúng màu (một lần, phía trên hình)
        fig.add_trace(go.Scatter(x=[None], y=[None], mode="markers", name=s,
                                 marker=dict(symbol="square", size=13, color=MISSING_COLORS[s], line=dict(color=TEXT, width=0.5))))
    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(dtick=2)
    fig.update_layout(height=36 * len(labels) + 110, margin=dict(l=10, r=10, t=40, b=10),
                      legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0))
    style(fig)
    fig.update_yaxes(showgrid=False)
    return fig
