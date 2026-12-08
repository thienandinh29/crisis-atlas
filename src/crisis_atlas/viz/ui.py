"""Trạng thái dùng chung giữa các trang Streamlit: khoảng thời gian đang chọn và quốc gia đang chọn.

Hai giá trị nằm ở khóa thường của st.session_state ("time_range", "country") để giữ nguyên khi đổi trang;
widget (thanh trượt, ô chọn nước) chỉ phản chiếu chúng. Lựa chọn trên biểu đồ chỉ được áp dụng khi nó khác lần trước,
để không ghi đè lên thao tác mới ở thanh bên.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from .data import core_countries, country_names, month_options


def _init() -> None:
    opts = month_options()
    st.session_state.setdefault("time_range", (opts[0], opts[-1]))
    st.session_state.setdefault("country", core_countries()[0])
    st.session_state.setdefault("mode", "historical")


def get_time_range() -> tuple[pd.Timestamp, pd.Timestamp]:
    _init()
    a, b = st.session_state["time_range"]
    return pd.Timestamp(a + "-01"), pd.Timestamp(b + "-01")


def get_country() -> str:
    _init()
    return st.session_state["country"]


def _sync_range() -> None:
    a, b = st.session_state["_tr_start"], st.session_state["_tr_end"]
    st.session_state["time_range"] = (a, b) if a <= b else (b, a)  # YYYY-MM so sánh chuỗi được


MODE_LABELS = {"historical": "Historical Atlas (fit toàn lịch sử)", "blind": "Blind Replay (fit đến 2005, đóng băng)"}


def _sync_mode() -> None:
    st.session_state["mode"] = st.session_state["_mode_widget"]


def get_mode() -> str:
    _init()
    return st.session_state["mode"]


def blind_now() -> pd.Timestamp | None:
    """Chế độ Blind Replay: tháng người xem đang đứng = tháng cuối của khoảng đã chọn, không sớm hơn replay_start.
    Chế độ Historical: None."""
    if get_mode() != "blind":
        return None
    from .data import replay_start
    return max(get_time_range()[1], replay_start())


def _sync_country() -> None:
    st.session_state["country"] = st.session_state["_country_widget"]


def sidebar_controls() -> None:
    """Hai thanh trượt (từ tháng, đến tháng) và ô chọn nước, đồng bộ với trạng thái dùng chung."""
    _init()
    opts = month_options()
    names = country_names()
    a, b = st.session_state["time_range"]
    st.session_state["_tr_start"], st.session_state["_tr_end"] = a, b
    st.session_state["_country_widget"] = st.session_state["country"]
    st.session_state["_mode_widget"] = st.session_state["mode"]
    st.sidebar.radio("Chế độ", list(MODE_LABELS), format_func=MODE_LABELS.get, key="_mode_widget", on_change=_sync_mode)
    st.sidebar.markdown("**Khoảng thời gian** (hoặc kéo hộp trên biểu đồ)")
    st.sidebar.select_slider("Từ tháng", options=opts, key="_tr_start", on_change=_sync_range)
    st.sidebar.select_slider("Đến tháng", options=opts, key="_tr_end", on_change=_sync_range)
    st.sidebar.selectbox("Quốc gia", core_countries(), format_func=lambda c: f"{names[c]} ({c})",
                         key="_country_widget", on_change=_sync_country)
    if st.sidebar.button("Bỏ chọn khoảng thời gian"):
        st.session_state["time_range"] = (opts[0], opts[-1])
        st.session_state["_last_sel"] = None
        st.rerun()


def apply_selection(event, page: str, set_country: bool = False) -> bool:
    """Đọc lựa chọn hộp/nhấp từ st.plotly_chart(on_select='rerun'). Trả về True nếu trạng thái dùng chung đổi."""
    pts = (event or {}).get("selection", {}).get("points", []) if event else []
    if not pts:
        return False
    xs = sorted(pd.to_datetime([p["x"] for p in pts if "x" in p]))
    if not xs:
        return False
    sig = (page, str(xs[0]), str(xs[-1]), tuple(sorted({str(p.get("y")) for p in pts}))[:3])
    if st.session_state.get("_last_sel") == sig:
        return False
    st.session_state["_last_sel"] = sig
    changed = False
    new_range = (xs[0].strftime("%Y-%m"), xs[-1].strftime("%Y-%m"))
    if len(xs) > 1 and new_range != st.session_state["time_range"]:
        st.session_state["time_range"] = new_range
        changed = True
    if set_country:
        ys = {p.get("y") for p in pts if p.get("y") is not None}
        if len(ys) == 1:
            code = str(next(iter(ys))).rsplit("(", 1)[-1].rstrip(")")
            if code in core_countries() and code != st.session_state["country"]:
                st.session_state["country"] = code
                changed = True
    return changed


def apply_country_click(event, page: str) -> bool:
    """Nhấp một nước trên bản đồ (customdata[0] = mã ISO-3): đặt quốc gia đang chọn dùng chung. Không đổi tháng hay khoảng thời gian."""
    pts = (event or {}).get("selection", {}).get("points", []) if event else []
    pts = [p for p in pts if p.get("customdata")]
    if not pts:
        return False
    country = str(pts[-1]["customdata"][0])
    sig = (page, country)
    if st.session_state.get("_last_country_click") == sig or country not in core_countries():
        return False
    st.session_state["_last_country_click"] = sig
    changed = country != st.session_state["country"]
    st.session_state["country"] = country
    return changed


def apply_point_click(event, page: str) -> bool:
    """Nhấp một điểm có customdata = [nước, tháng YYYY-MM, ...]: đặt quốc gia đang chọn và tháng hiện tại của bản đồ."""
    pts = (event or {}).get("selection", {}).get("points", []) if event else []
    pts = [p for p in pts if p.get("customdata")]
    if not pts:
        return False
    cd = pts[-1]["customdata"]
    country, month = str(cd[0]), str(cd[1])
    sig = (page, country, month)
    if st.session_state.get("_last_click") == sig:
        return False
    st.session_state["_last_click"] = sig
    if country in core_countries():
        st.session_state["country"] = country
    st.session_state["map_month"] = month
    return True
