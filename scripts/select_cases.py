"""Chọn 8 ca cho mini user study: 2 bộ (S1, S2), mỗi bộ 2 ca khủng hoảng thật và 2 báo động giả.

    uv run python scripts/select_cases.py

Quy tắc (config/settings.yaml, mục user_study), cố định trước khi xem kết quả:
- chỉ từ 2006-01 đến 2023-12 (Blind Replay); nhãn 3σ;
- ca thật: tháng khóa = khởi phát − 6 (cả 12 tháng sau chứa khởi phát); bỏ làn sóng 2008, 2020 và các đợt quá nổi tiếng;
- báo động giả: tháng 'normal', y12 = 0, cách mọi khởi phát ≥ 24 tháng, chọn tháng CĂNG THẲNG gần đây nhất: EMP/ngưỡng lớn nhất trong 12 tháng
  đến hết t (chỉ số hiện ở cả hai giao diện, không phụ thuộc Lift nên không thiên vị giao diện mới);
- tối đa max_per_country ca mỗi nước, hai ca cùng nước cách nhau ≥ 36 tháng; chọn lần lượt theo thứ tự thời gian (ca thật) hoặc mức căng thẳng giảm dần (ca giả).
Ghi: user_study/cases.csv (ca, bộ, nước, tháng; không có đáp án) và user_study/cases_key.csv (kèm đáp án; không commit).
"""

from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from crisis_atlas.analysis.spaces import load_dataset
from crisis_atlas.config import PROCESSED_DIR, ROOT, settings


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    cfg = settings()
    us = cfg["user_study"]
    df = load_dataset()
    ss = pd.read_csv(PROCESSED_DIR / "state_space_blind.csv", parse_dates=["date"])[["date", "country", "lift"]]
    df = df.merge(ss, on=["date", "country"], how="left")
    df["emp_ratio"] = df["emp"] / df["thr_3s"]
    df["stress12"] = df.groupby("country")["emp_ratio"].transform(lambda s: s.rolling(12, min_periods=12).max())
    eps = pd.read_csv(ROOT / "reports" / "emp_episodes.csv", parse_dates=["onset", "end"])
    eps = eps[(eps.k == 3.0) & (~eps.pre_window) & eps.country.isin(cfg["countries"])]
    lo, hi = pd.Timestamp(cfg["period"]["replay_start"] + "-01"), pd.Timestamp("2023-12-01")

    # --- ca thật
    famous = set(us["exclude_famous"])
    chosen: dict[str, list[int]] = {}  # nước -> các tháng (chỉ số tháng) đã chọn

    def allowed(country: str, m_idx: int) -> bool:
        prev = chosen.get(country, [])
        return len(prev) < us["max_per_country"] and all(abs(m_idx - p) >= us["same_country_min_gap_months"] for p in prev)

    trues = []
    for _, e in eps.sort_values("onset").iterrows():
        tag = f"{e.country} {e.onset:%Y-%m}"
        t = e.onset - pd.DateOffset(months=us["true_offset_months"])
        if e.wave in us["exclude_waves"] or tag in famous or not lo <= t <= hi or not allowed(e.country, t.year * 12 + t.month - 1):
            continue
        r = df[(df.country == e.country) & (df.date == t)]
        if r.empty or r.iloc[0].phase_3s != "pre" or r.iloc[0].y12_3s != 1:
            continue
        trues.append({"country": e.country, "month": f"{t:%Y-%m}", "truth": 1, "onset": f"{e.onset:%Y-%m}", "lift": r.iloc[0].lift,
                      "stress12": r.iloc[0].stress12})
        chosen.setdefault(e.country, []).append(t.year * 12 + t.month - 1)
        if len(trues) == us["n_true"]:
            break

    # --- báo động giả
    onset_idx = {c: (g.onset.dt.year * 12 + g.onset.dt.month - 1).to_numpy() for c, g in eps.groupby("country")}
    cand = df[(df.date >= lo) & (df.date <= hi) & (df.phase_3s == "normal") & (df.y12_3s == 0) & df.lift.notna() & df.stress12.notna()
              & ~df.wave.isin(us["exclude_waves"])].copy()
    ok = [bool(np.all(np.abs(onset_idx.get(c, np.array([10**9])) - m) >= us["false_min_gap_months"]))
          for c, m in zip(cand.country, cand.month_idx, strict=True)]
    cand = cand[ok].sort_values("stress12", ascending=False)
    falses = []
    for _, r in cand.iterrows():
        if not allowed(r.country, int(r.month_idx)):
            continue
        falses.append({"country": r.country, "month": f"{r.date:%Y-%m}", "truth": 0, "onset": "", "lift": r.lift, "stress12": r.stress12})
        chosen.setdefault(r.country, []).append(int(r.month_idx))
        if len(falses) == us["n_false"]:
            break
    if len(trues) < us["n_true"] or len(falses) < us["n_false"]:
        raise SystemExit(f"Không đủ ca: thật {len(trues)}/{us['n_true']}, giả {len(falses)}/{us['n_false']}")

    # --- chia bộ, xáo thứ tự trong bộ bằng seed cố định
    rng = np.random.default_rng(2026)
    rows = []
    for k, (sname, idx) in enumerate(us["sets"].items()):
        items = [trues[j] for j in idx] + [falses[j] for j in idx]
        items = [items[j] for j in rng.permutation(len(items))]
        for n, it in enumerate(items):
            rows.append({"case": f"C{k * len(items) + n + 1}", "set": sname, **it})
    key = pd.DataFrame(rows)
    key.to_csv(ROOT / "user_study" / "cases_key.csv", index=False, encoding="utf-8-sig")
    key[["case", "set", "country", "month"]].to_csv(ROOT / "user_study" / "cases.csv", index=False, encoding="utf-8-sig")
    print(key.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
