"""Kịch bản theo vai cho trang "Đáp ứng User Stories": đứng ở vai người dùng, dùng app ở một tháng, rồi đối chiếu với điều xảy ra sau đó.

US1 (giám đốc rủi ro): ở tháng X, chỉ dùng dữ liệu đến hết X (chuẩn hóa đóng băng như Blind Replay), lấy danh sách theo dõi của
Module 2. Sau đó, tách riêng, đối chiếu với các đợt khởi phát trong 12 tháng sau X. Phần đối chiếu dùng tương lai **có chủ đích**:
nó chấm danh sách, không đi vào danh sách. Đây là minh họa mô tả, không phải đánh giá năng lực dự báo.
"""

from __future__ import annotations

import pandas as pd

from crisis_atlas.config import ROOT, settings
from crisis_atlas.viz import data


def us1_watchlist(month: str, panel: pd.DataFrame | None = None) -> pd.DataFrame:
    """Danh sách theo dõi đúng như Module 2 ở chế độ Blind Replay, đứng ở `month`."""
    t = pd.Timestamp(month + "-01")
    panel = data.load_panel() if panel is None else panel
    zs = {ch: data.exposure_matrix(panel, ch, as_of=t, frozen=True)[0] for ch in settings()["transmission_channels"]}
    return data.vulnerability_table(zs, t, data.country_names())


def _onsets_after(month: str) -> pd.DataFrame:
    """Các đợt khởi phát (3σ và 2σ) của 12 nước trong `pre_crisis_horizon_months` tháng sau `month`."""
    t = pd.Timestamp(month + "-01")
    horizon = settings()["labels"]["pre_crisis_horizon_months"]
    ep = pd.read_csv(ROOT / "reports" / "emp_episodes.csv", parse_dates=["onset"])
    ep = ep[ep.country.isin(data.core_countries()) & ~ep.pre_window]
    return ep[(ep.onset > t) & (ep.onset <= t + pd.DateOffset(months=horizon))]


def _first_onsets(month: str) -> dict:
    """(nước, k) -> tháng khởi phát đầu tiên trong 12 tháng sau `month` (k = 3σ và 2σ)."""
    after = _onsets_after(month)
    first = {}
    for k in (3.0, 2.0):
        for r in after[after.k == k].sort_values("onset").itertuples():
            first.setdefault((r.country, k), r.onset)
    return first


def _outcome_text(first: dict, c: str) -> str:
    if (c, 3.0) in first:
        return f"khởi phát 3σ {first[(c, 3.0)]:%Y-%m}"
    if (c, 2.0) in first:
        return f"chỉ vượt 2σ {first[(c, 2.0)]:%Y-%m}"
    return "không"


def us1_scenario(month: str, panel: pd.DataFrame | None = None) -> dict:
    """Danh sách theo dõi (top `list_size`) ở `month`, rồi đối chiếu với khởi phát trong 12 tháng sau.

    Trả về bảng để hiển thị và các nhóm: trong danh sách và có khởi phát 3σ (hoặc chỉ 2σ), trong danh sách nhưng không có gì,
    và có khởi phát 3σ nhưng không nằm trong danh sách."""
    cfg = settings()["us1_watch"]
    watch = us1_watchlist(month, panel)
    code = watch["Nước"].str.extract(r"\((\w+)\)$")[0]
    listed = list(code.head(cfg["list_size"]))
    first = _first_onsets(month)
    top = cfg["top"]
    table = pd.DataFrame({
        "Thứ tự": range(1, len(listed) + 1),
        "Nước": list(watch["Nước"].head(len(listed))),
        f"Kênh trong top {top}": list(watch[f"Các kênh trong top {top}"].head(len(listed))),
        f"Trong {settings()['labels']['pre_crisis_horizon_months']} tháng sau (đối chiếu, dùng tương lai)": [_outcome_text(first, c) for c in listed],
    })
    hit3 = [c for c in listed if (c, 3.0) in first]
    hit2 = [c for c in listed if (c, 3.0) not in first and (c, 2.0) in first]
    quiet = [c for c in listed if c not in hit3 + hit2]
    missed3 = sorted({c for (c, k) in first if k == 3.0} - set(listed))
    return {"month": month, "table": table, "listed": listed, "hit3": hit3, "hit2": hit2, "quiet": quiet,
            "missed3": [(c, f"{first[(c, 3.0)]:%Y-%m}") for c in missed3]}


def us2_scenario(month: str, rd=None) -> dict:
    """US2 (chuyên viên) xem xét từng nước trong danh sách theo dõi của US1 ở `month`, bằng đúng bằng chứng của Blind Replay
    (Lift qua k, 5 giai đoạn tương tự đã biết kết cục), chỉ dùng thông tin đến hết `month`.

    Quy tắc "cảnh báo" đặt trước trong config (`us2_role.warn_if_lift_lo_above`): cả dải Lift qua k nằm trên mức đó.
    Cột cuối đối chiếu với điều xảy ra sau đó (dùng tương lai, chỉ để chấm)."""
    from crisis_atlas.analysis import replay as rp

    rd = rp.load_replay_data() if rd is None else rd
    names = data.country_names()
    thr = settings()["us2_role"]["warn_if_lift_lo_above"]
    listed = us1_scenario(month)["listed"]
    first = _first_onsets(month)
    rows = []
    for c in listed:
        i = rp.row_index(rd, c, month)
        lf, an = rp.current_lift(rd, i), rp.analog_table(rd, i)
        warn = bool(pd.notna(lf["lo"]) and lf["lo"] > thr)
        rows.append({"Nước": f"{names[c]} ({c})", "Lift (k = 20)": round(float(lf["lift"]), 2),
                     "Dải Lift qua k": f"{lf['lo']:.2f}–{lf['hi']:.2f}",
                     "Giai đoạn tương tự có khủng hoảng": f"{int((an['outcome'] == 'có').sum())}/{len(an)}",
                     "Kết luận của chuyên viên": "cảnh báo" if warn else "không đủ căn cứ cảnh báo",
                     "Sau đó (đối chiếu, dùng tương lai)": _outcome_text(first, c), "_code": c, "_warn": warn})
    tb = pd.DataFrame(rows)
    hit = [r["_code"] for r in rows if r["_warn"] and (r["_code"], 3.0) in first]
    false_alarm = [r["_code"] for r in rows if r["_warn"] and (r["_code"], 3.0) not in first]
    missed = [r["_code"] for r in rows if not r["_warn"] and (r["_code"], 3.0) in first]
    quiet = [r["_code"] for r in rows if not r["_warn"] and (r["_code"], 3.0) not in first]
    return {"month": month, "table": tb.drop(columns=["_code", "_warn"]), "pi": float(rp.current_lift(rd, i)["pi"]),
            "hit": hit, "false_alarm": false_alarm, "missed": missed, "quiet": quiet}
