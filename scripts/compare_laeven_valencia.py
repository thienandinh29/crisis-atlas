"""Đối chiếu mô tả các đợt EMP với cơ sở dữ liệu Laeven & Valencia (IMF WP 2026/094).

    uv run python scripts/compare_laeven_valencia.py

Cần tải tay file vào data/external/ (tên trong config `labels.cross_check.lv_file`); trang IMF từ chối tải bằng script.
Ghi reports/laeven_valencia_check.md và hai CSV (laeven_valencia_check.csv: mỗi khủng hoảng ngân hàng; laeven_valencia_check_emp.csv: mỗi đợt EMP 3σ).

QUAN TRỌNG: file 2026 là cơ sở dữ liệu khủng hoảng **NGÂN HÀNG**, chỉ có năm bắt đầu và kết thúc (không có tháng) và không có cột khủng
hoảng tiền tệ. Nhãn của đồ án là áp lực ngoại hối (tiền tệ). Vì vậy đây KHÔNG phải kiểm chứng nhãn mà chỉ cho biết các đợt áp lực ngoại hối
có đi cùng khủng hoảng ngân hàng ("khủng hoảng song hành") hay không. Muốn kiểm chứng đúng loại cần bản 2018 (1970-2017), có khủng hoảng tiền tệ.

Quy tắc ghép đặt trong config trước khi xem kết quả (labels.cross_check.lv_tolerance_years): một khởi phát EMP trùng một khủng hoảng ngân hàng của
cùng nước khi nằm trong [năm bắt đầu - tol, năm bắt đầu + tol]. Script không đổi nhãn, ngưỡng hay kết quả nào.
"""

from __future__ import annotations

import re
import sys

import pandas as pd

from crisis_atlas.config import EXTERNAL_DIR, ROOT, settings

SHEET = "Crisis Resolution and Outcomes"
ALIASES = {"türkiye": "turkey", "turkiye": "turkey"}  # tên nước ở L&V khác tên trong config


def clean_name(s: object) -> str:
    """Bỏ số chú thích kiểu ' 5/' và khoảng trắng thừa; đổi tên khác với config."""
    t = re.sub(r"\s+\d+/\s*$", "", str(s)).strip()
    t = re.sub(r"\s+", " ", t).lower()
    return ALIASES.get(t, t)


def clean_year(v: object) -> int | None:
    """'1985 5/' -> 1985; 1997 -> 1997; '...' hoặc rỗng -> None."""
    m = re.match(r"\s*(\d{4})", str(v))
    return int(m.group(1)) if m else None


def load_banking(path, iso_by_name: dict[str, str]) -> pd.DataFrame:
    """Khủng hoảng ngân hàng của các nước trong config: country (ISO-3), start, end (năm)."""
    raw = pd.read_excel(path, sheet_name=SHEET)
    cols = {str(c).strip().lower(): c for c in raw.columns}
    if not {"country", "start", "end"} <= set(cols):
        raise ValueError(f"Sheet {SHEET!r} không có cột Country/Start/End: {list(raw.columns)}")
    df = pd.DataFrame({"name": raw[cols["country"]].map(clean_name), "start": raw[cols["start"]].map(clean_year),
                       "end": raw[cols["end"]].map(clean_year)}).dropna(subset=["start"])  # dòng chú thích cuối bảng không có năm
    df["country"] = df["name"].map(iso_by_name)
    return df.dropna(subset=["country"])[["country", "start", "end"]].astype({"start": int}).sort_values(["country", "start"]).reset_index(drop=True)


def near(onsets: pd.Series, year: int, tol: int) -> list[str]:
    """Các tháng khởi phát (YYYY-MM) nằm trong [year - tol, year + tol]."""
    return sorted(o for o in onsets if year - tol <= int(o[:4]) <= year + tol)


def match(emp: pd.DataFrame, banking: pd.DataFrame, tol: int, window_start: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(a) mỗi khủng hoảng ngân hàng có đợt EMP gần không; (b) mỗi đợt EMP 3σ trong cửa sổ có khủng hoảng ngân hàng gần không."""
    rows = []
    for r in banking.itertuples():
        e = emp[emp.country == r.country]
        rows.append({"country": r.country, "lv_start": r.start, "lv_end": r.end,
                     "emp3_near": ", ".join(near(e[e.threshold == "3σ"].onset_month, r.start, tol)),
                     "emp2_near": ", ".join(near(e[e.threshold == "2σ"].onset_month, r.start, tol))})
    a = pd.DataFrame(rows)
    e3 = emp[(emp.threshold == "3σ") & (emp.onset_month >= window_start)]
    rows = []
    for r in e3.itertuples():
        b = banking[banking.country == r.country]
        hit = [int(y) for y in b.start if int(y) - tol <= int(r.onset_month[:4]) <= int(y) + tol]
        rows.append({"country": r.country, "onset_month": r.onset_month, "wave": r.wave, "lv_start_near": ", ".join(map(str, hit))})
    return a, pd.DataFrame(rows)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    cfg = settings()
    cc = cfg["labels"]["cross_check"]
    path = EXTERNAL_DIR / cc["lv_file"]
    if not path.exists():
        print(f"Chưa có {path}. Tải tay từ https://ideas.repec.org/p/imf/imfwpa/2026-094.html rồi đặt đúng tên này.")
        return
    tol = int(cc["lv_tolerance_years"])
    iso_by_name = {v["name_en"].lower(): k for k, v in cfg["countries"].items()}
    banking = load_banking(path, iso_by_name)
    emp = pd.read_csv(ROOT / "reports" / "emp_episode_list.csv", encoding="utf-8-sig")
    w0 = cfg["period"]["start"]
    start_year = int(w0[:4])
    # khủng hoảng bắt đầu trước cửa sổ một năm vẫn xét (vd. Mexico 1994, kéo sang 1995)
    inwin = banking[banking.start >= start_year - tol].copy()
    outside = banking[banking.start < start_year - tol]
    a, b = match(emp, inwin, tol, w0)
    a["in_window"] = True
    a.to_csv(ROOT / "reports" / "laeven_valencia_check.csv", index=False, encoding="utf-8-sig")
    b.to_csv(ROOT / "reports" / "laeven_valencia_check_emp.csv", index=False, encoding="utf-8-sig")
    n_a, n_a3 = len(a), int((a.emp3_near != "").sum())
    n_a2 = int(((a.emp3_near != "") | (a.emp2_near != "")).sum())
    n_b, n_b3 = len(b), int((b.lv_start_near != "").sum())
    missing = [k for k in cfg["countries"] if k not in set(banking.country)]
    lines = [
        "# Đối chiếu đợt EMP với Laeven & Valencia (khủng hoảng ngân hàng)",
        "",
        f"Nguồn: `{cc['lv_file']}` (IMF WP 2026/094, Laeven & Valencia 2026). **Đây là cơ sở dữ liệu khủng hoảng NGÂN HÀNG theo năm, không có khủng hoảng "
        "tiền tệ.** Vì vậy bảng dưới KHÔNG kiểm chứng nhãn áp lực ngoại hối; nó chỉ cho biết các đợt áp lực ngoại hối có đi cùng khủng hoảng ngân hàng "
        "(\"khủng hoảng song hành\") hay không. Kiểm chứng đúng loại cần bản 2018 (1970–2017), có cả khủng hoảng tiền tệ.",
        "",
        f"Quy tắc ghép (đặt trong config trước khi xem kết quả): khởi phát EMP trùng khủng hoảng ngân hàng của cùng nước khi nằm trong "
        f"[năm bắt đầu − {tol}, năm bắt đầu + {tol}] (L&V chỉ có năm, nên cửa sổ là {2 * tol + 1} năm). Cửa sổ rộng nên một phần trùng hợp là ngẫu nhiên, "
        "nhất là ở nước có nhiều đợt (Ấn Độ, Argentina, Chile).",
        "",
        f"- Khủng hoảng ngân hàng của 12 nước bắt đầu từ {start_year - tol}: **{n_a}**; trong đó có đợt EMP 3σ gần: **{n_a3}**; có đợt EMP 3σ hoặc 2σ gần: **{n_a2}**.",
        f"- Đợt EMP 3σ trong cửa sổ nghiên cứu: **{n_b}**; trong đó có khủng hoảng ngân hàng gần: **{n_b3}**; không có: **{n_b - n_b3}**.",
        f"- Nước trong config không có dòng nào ở L&V: {', '.join(missing) if missing else 'không'}.",
        "",
        "## Khủng hoảng ngân hàng (L&V) và đợt EMP gần",
        "",
        a.drop(columns="in_window").rename(columns={"country": "Nước", "lv_start": "L&V bắt đầu", "lv_end": "L&V kết thúc", "emp3_near": "Khởi phát EMP 3σ gần",
                                                    "emp2_near": "Khởi phát EMP 2σ gần"}).replace("", "—").to_markdown(index=False),
        "",
        "## Đợt EMP 3σ và khủng hoảng ngân hàng gần",
        "",
        b.rename(columns={"country": "Nước", "onset_month": "Khởi phát", "wave": "Làn sóng", "lv_start_near": "L&V bắt đầu gần"}).replace("", "—").to_markdown(index=False),
        "",
    ]
    if len(outside):
        lines += ["## Khủng hoảng ngân hàng bắt đầu trước cửa sổ (không ghép)", "",
                  ", ".join(f"{r.country} {r.start}" for r in outside.itertuples()), ""]
    lines += ["Ngoài ra: L&V chỉ ghi năm; nhãn EMP của đồ án theo tháng; hai bên đo hai hiện tượng khác nhau, nên một đợt EMP không có khủng hoảng ngân hàng đi kèm "
              "không phải là sai nhãn.", ""]
    (ROOT / "reports" / "laeven_valencia_check.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[:14]))
    print("Đã ghi reports/laeven_valencia_check.md và hai file .csv")


if __name__ == "__main__":
    main()
