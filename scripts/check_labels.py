"""Kiểm tra tạm: nhãn EMP có rơi gần các đợt áp lực tiền tệ nổi tiếng không.

    uv run python scripts/check_labels.py

Đọc reports/emp_episodes.csv và config/known_episodes.yaml, ghi reports/known_episodes_check.md.
Đây KHÔNG phải đối chiếu Laeven & Valencia (xem plan.md).
"""

from __future__ import annotations

import sys

import pandas as pd
import yaml

from crisis_atlas.config import CONFIG_DIR, ROOT
from crisis_atlas.labels.emp import month_index

REPORTS = ROOT / "reports"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    spec = yaml.safe_load((CONFIG_DIR / "known_episodes.yaml").read_text(encoding="utf-8"))
    tol = spec["tolerance_months"]
    eps = pd.read_csv(REPORTS / "emp_episodes.csv", parse_dates=["onset", "end"])

    rows = []
    for ev in spec["events"]:
        d = pd.Timestamp(ev["date"] + "-01")
        row = {"country": ev["country"], "date": ev["date"], "note": ev["note"]}
        for k, tag in ((3.0, "3σ"), (2.0, "2σ")):
            e = eps[(eps.country == ev["country"]) & (eps.k == k)]
            gap = month_index(e.onset) - month_index([d])[0]
            hit = e[abs(gap) <= tol]
            row[tag] = (hit.onset.iloc[0].strftime("%Y-%m") if len(hit) else "—")
        rows.append(row)
    df = pd.DataFrame(rows)
    n = len(df)
    h3, h2 = int((df["3σ"] != "—").sum()), int((df["2σ"] != "—").sum())

    # độ chính xác ngược: bao nhiêu đợt 3σ trong cửa sổ nằm gần một sự kiện trong danh sách
    e3 = eps[(eps.k == 3.0) & (~eps.pre_window) & (eps.country != "VNM")]
    near = 0
    for _, r in e3.iterrows():
        ev = [pd.Timestamp(x["date"] + "-01") for x in spec["events"] if x["country"] == r.country]
        near += any(abs(month_index([r.onset])[0] - month_index([d])[0]) <= tol for d in ev)
    out = ["# Kiểm tra tạm với các đợt nổi tiếng (không phải Laeven & Valencia)\n",
           f"Danh sách {n} sự kiện ở `config/known_episodes.yaml` (viết từ hiểu biết chung, cố định trước khi xem kết quả). "
           f"Khớp nếu khởi phát của đợt EMP nằm trong ±{tol} tháng.\n",
           f"- **3σ:** khớp {h3}/{n} sự kiện.",
           f"- **2σ:** khớp {h2}/{n} sự kiện.",
           f"- Theo chiều ngược lại: {near}/{len(e3)} đợt 3σ trong cửa sổ nằm gần một sự kiện trong danh sách "
           "(danh sách chỉ có các sự kiện nổi tiếng nên con số này không phải độ chính xác).\n",
           df.to_markdown(index=False), "",
           "Cột 3σ/2σ ghi tháng khởi phát của đợt khớp; \"—\" là không có đợt nào trong ± dung sai.", ""]
    (REPORTS / "known_episodes_check.md").write_text("\n".join(out), encoding="utf-8")
    print(f"3σ: {h3}/{n}; 2σ: {h2}/{n}; đợt 3σ gần sự kiện: {near}/{len(e3)}")
    print(df.to_string(index=False))


if __name__ == "__main__":
    main()
