"""Đối chiếu mô tả các đợt EMP với cơ sở dữ liệu Laeven & Valencia.

    uv run python scripts/compare_laeven_valencia.py

Hai file tải tay trong data/external/ (tên trong config `labels.cross_check`); trang IMF từ chối tải bằng script. Script làm phần nào có file:

1. Bản 2018 (WP/18/206, 1970-2017), sheet "Crisis Years", cột "Currency Crisis": **khủng hoảng TIỀN TỆ** theo năm. Đây là đối chiếu đúng loại với nhãn EMP.
   Ghi reports/laeven_valencia_currency_check.md và hai CSV (…_currency_check.csv: mỗi khủng hoảng tiền tệ; …_currency_check_emp.csv: mỗi đợt EMP 3σ).
2. Bản 2026 (WP/2026/094), sheet "Crisis Resolution and Outcomes": khủng hoảng **NGÂN HÀNG** theo năm, không có khủng hoảng tiền tệ. Chỉ cho biết đợt áp lực
   ngoại hối có đi cùng khủng hoảng ngân hàng hay không, KHÔNG kiểm chứng nhãn. Ghi reports/laeven_valencia_check.md và hai CSV.

Quy tắc ghép đặt trong config trước khi xem kết quả: một khởi phát EMP trùng một khủng hoảng của cùng nước khi nằm trong [năm L&V − tol, năm L&V + tol]
(`lv_tolerance_years`; L&V chỉ có năm, nên cửa sổ 3 năm và một phần trùng hợp là ngẫu nhiên). Bản 2018 hết ở `lv2018_last_year`: đợt EMP muộn hơn không được so.
Script không đổi nhãn, ngưỡng hay kết quả nào.
"""

from __future__ import annotations

import re
import sys

import pandas as pd

from crisis_atlas.config import EXTERNAL_DIR, ROOT, settings

SHEET_2026 = "Crisis Resolution and Outcomes"
SHEET_2018 = "Crisis Years"
ALIASES = {"türkiye": "turkey", "turkiye": "turkey"}  # tên nước ở L&V khác tên trong config
SHEET = SHEET_2026  # tên cũ, giữ cho các test đã có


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
    """Khủng hoảng ngân hàng (bản 2026) của các nước trong config: country (ISO-3), start, end (năm)."""
    raw = pd.read_excel(path, sheet_name=SHEET_2026)
    cols = {str(c).strip().lower(): c for c in raw.columns}
    if not {"country", "start", "end"} <= set(cols):
        raise ValueError(f"Sheet {SHEET_2026!r} không có cột Country/Start/End: {list(raw.columns)}")
    df = pd.DataFrame({"name": raw[cols["country"]].map(clean_name), "start": raw[cols["start"]].map(clean_year),
                       "end": raw[cols["end"]].map(clean_year)}).dropna(subset=["start"])  # dòng chú thích cuối bảng không có năm
    df["country"] = df["name"].map(iso_by_name)
    return df.dropna(subset=["country"])[["country", "start", "end"]].astype({"start": int}).sort_values(["country", "start"]).reset_index(drop=True)


def load_currency(path, iso_by_name: dict[str, str]) -> pd.DataFrame:
    """Khủng hoảng tiền tệ (bản 2018): mỗi nước một ô nhiều năm ('1975, 1981, 2002') tách thành mỗi năm một dòng; cột country, start (= năm), end (= năm)."""
    raw = pd.read_excel(path, sheet_name=SHEET_2018, header=0)
    name_col = next((c for c in raw.columns if str(c).strip().lower() == "country"), None)
    cur_col = next((c for c in raw.columns if "currency" in str(c).lower()), None)
    if name_col is None or cur_col is None:
        raise ValueError(f"Sheet {SHEET_2018!r} không có cột Country và Currency Crisis: {list(raw.columns)}")
    rows = []
    for name, cell in zip(raw[name_col], raw[cur_col], strict=True):
        iso = iso_by_name.get(clean_name(name))
        if iso is None:
            continue
        for y in re.findall(r"\b(\d{4})\b", str(cell)):
            rows.append({"country": iso, "start": int(y), "end": int(y)})
    return pd.DataFrame(rows, columns=["country", "start", "end"]).sort_values(["country", "start"]).reset_index(drop=True)


def near(onsets: pd.Series, year: int, tol: int) -> list[str]:
    """Các tháng khởi phát (YYYY-MM) nằm trong [year - tol, year + tol]."""
    return sorted(o for o in onsets if year - tol <= int(o[:4]) <= year + tol)


def match(emp: pd.DataFrame, crises: pd.DataFrame, tol: int, window_start: str, last_year: int | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(a) mỗi khủng hoảng L&V có đợt EMP gần không; (b) mỗi đợt EMP 3σ trong cửa sổ (và không muộn hơn last_year) có khủng hoảng L&V gần không."""
    rows = []
    for r in crises.itertuples():
        e = emp[emp.country == r.country]
        rows.append({"country": r.country, "lv_start": r.start, "lv_end": r.end,
                     "emp3_near": ", ".join(near(e[e.threshold == "3σ"].onset_month, r.start, tol)),
                     "emp2_near": ", ".join(near(e[e.threshold == "2σ"].onset_month, r.start, tol))})
    a = pd.DataFrame(rows, columns=["country", "lv_start", "lv_end", "emp3_near", "emp2_near"])
    e3 = emp[(emp.threshold == "3σ") & (emp.onset_month >= window_start)]
    if last_year is not None:
        e3 = e3[e3.onset_month.str[:4].astype(int) <= last_year]
    rows = []
    for r in e3.itertuples():
        b = crises[crises.country == r.country]
        hit = [int(y) for y in b.start if int(y) - tol <= int(r.onset_month[:4]) <= int(y) + tol]
        rows.append({"country": r.country, "onset_month": r.onset_month, "wave": r.wave, "lv_start_near": ", ".join(map(str, hit))})
    return a, pd.DataFrame(rows, columns=["country", "onset_month", "wave", "lv_start_near"])


def _table(df: pd.DataFrame, names: dict[str, str]) -> str:
    return df.rename(columns=names).replace("", "—").to_markdown(index=False)


def _write(stem: str, a: pd.DataFrame, b: pd.DataFrame, lines: list[str]) -> None:
    a.to_csv(ROOT / "reports" / f"{stem}.csv", index=False, encoding="utf-8-sig")
    b.to_csv(ROOT / "reports" / f"{stem}_emp.csv", index=False, encoding="utf-8-sig")
    (ROOT / "reports" / f"{stem}.md").write_text("\n".join(lines), encoding="utf-8")


def run_currency(cfg: dict, emp: pd.DataFrame, iso_by_name: dict[str, str]) -> None:
    cc = cfg["labels"]["cross_check"]
    path = EXTERNAL_DIR / cc["lv2018_file"]
    if not path.exists():
        print(f"Chưa có {path} (bản 2018, khủng hoảng tiền tệ): bỏ qua phần này.")
        return
    tol, last = int(cc["lv_tolerance_years"]), int(cc["lv2018_last_year"])
    w0 = cfg["period"]["start"]
    cur = load_currency(path, iso_by_name)
    inwin = cur[(cur.start >= int(w0[:4])) & (cur.start <= last)]
    before = cur[cur.start < int(w0[:4])]
    a, b = match(emp, inwin, tol, w0, last_year=last)
    n_a, n_a3 = len(a), int((a.emp3_near != "").sum())
    n_a23 = int(((a.emp3_near != "") | (a.emp2_near != "")).sum())
    n_b, n_b3 = len(b), int((b.lv_start_near != "").sum())
    after = int(((emp.threshold == "3σ") & (emp.onset_month.str[:4].astype(int) > last)).sum())
    nolv = [k for k in cfg["countries"] if k not in set(inwin.country)]
    lines = [
        "# Đối chiếu đợt EMP với Laeven & Valencia 2018 (khủng hoảng TIỀN TỆ)",
        "",
        f"Nguồn: `{cc['lv2018_file']}` (IMF WP/18/206, Laeven & Valencia 2018), sheet `{SHEET_2018}`, cột Currency Crisis: các năm khủng hoảng tiền tệ, 1970–{last}. "
        "L&V chỉ ghi **năm**, còn nhãn EMP của đồ án theo **tháng** và theo ngưỡng riêng từng nước; hai tiêu chí khác nhau (định nghĩa của L&V dựa trên mức mất giá danh nghĩa "
        "theo năm), nên đây là đối chiếu mô tả, không phải \"đáp án\".",
        "",
        f"Quy tắc ghép (đặt trong config trước khi ghép): khởi phát EMP trùng khủng hoảng L&V của cùng nước khi nằm trong [năm L&V − {tol}, năm L&V + {tol}] "
        f"(cửa sổ {2 * tol + 1} năm; một phần trùng hợp là ngẫu nhiên, nhất là ở nước có nhiều đợt). Đợt EMP sau {last} ({after} đợt 3σ) không được so vì file hết ở {last}.",
        "",
        f"- Khủng hoảng tiền tệ L&V của 12 nước trong {w0[:4]}–{last}: **{n_a}**; có đợt EMP 3σ gần: **{n_a3}**; có đợt EMP 3σ hoặc 2σ gần: **{n_a23}**.",
        f"- Đợt EMP 3σ trong {w0[:4]}–{last}: **{n_b}**; có khủng hoảng tiền tệ L&V gần: **{n_b3}**; không có: **{n_b - n_b3}**.",
        f"- Nước không có khủng hoảng tiền tệ L&V nào trong {w0[:4]}–{last}: {', '.join(nolv) if nolv else 'không'}.",
        "",
        "## Khủng hoảng tiền tệ (L&V) và đợt EMP gần",
        "",
        _table(a.drop(columns="lv_end"), {"country": "Nước", "lv_start": "Năm L&V", "emp3_near": "Khởi phát EMP 3σ gần", "emp2_near": "Khởi phát EMP 2σ gần"}),
        "",
        f"## Đợt EMP 3σ trong {w0[:4]}–{last} và khủng hoảng tiền tệ gần",
        "",
        _table(b, {"country": "Nước", "onset_month": "Khởi phát", "wave": "Làn sóng", "lv_start_near": "Năm L&V gần"}),
        "",
    ]
    if len(before):
        lines += [f"## Khủng hoảng tiền tệ trước {w0[:4]} (không ghép)", "", ", ".join(f"{r.country} {r.start}" for r in before.itertuples()), ""]
    lines += ["Một đợt EMP không có khủng hoảng L&V đi kèm (hoặc ngược lại) không tự nó là sai nhãn: L&V đòi mất giá ≥ 30% trong năm, EMP gộp cả mất dự trữ và dùng ngưỡng riêng từng nước.", ""]
    _write("laeven_valencia_currency_check", a, b, lines)
    print("\n".join(lines[8:12]))
    print("Đã ghi reports/laeven_valencia_currency_check.md và hai file .csv")


def run_banking(cfg: dict, emp: pd.DataFrame, iso_by_name: dict[str, str]) -> None:
    cc = cfg["labels"]["cross_check"]
    path = EXTERNAL_DIR / cc["lv_file"]
    if not path.exists():
        print(f"Chưa có {path} (bản 2026, khủng hoảng ngân hàng): bỏ qua phần này.")
        return
    tol = int(cc["lv_tolerance_years"])
    banking = load_banking(path, iso_by_name)
    w0 = cfg["period"]["start"]
    start_year = int(w0[:4])
    # khủng hoảng bắt đầu trước cửa sổ một năm vẫn xét (vd. Mexico 1994, kéo sang 1995)
    inwin = banking[banking.start >= start_year - tol].copy()
    outside = banking[banking.start < start_year - tol]
    a, b = match(emp, inwin, tol, w0)
    n_a, n_a3 = len(a), int((a.emp3_near != "").sum())
    n_a2 = int(((a.emp3_near != "") | (a.emp2_near != "")).sum())
    n_b, n_b3 = len(b), int((b.lv_start_near != "").sum())
    missing = [k for k in cfg["countries"] if k not in set(banking.country)]
    lines = [
        "# Đối chiếu đợt EMP với Laeven & Valencia 2026 (khủng hoảng ngân hàng)",
        "",
        f"Nguồn: `{cc['lv_file']}` (IMF WP 2026/094, Laeven & Valencia 2026). **Đây là cơ sở dữ liệu khủng hoảng NGÂN HÀNG theo năm, không có khủng hoảng "
        "tiền tệ.** Vì vậy bảng dưới KHÔNG kiểm chứng nhãn áp lực ngoại hối; nó chỉ cho biết các đợt áp lực ngoại hối có đi cùng khủng hoảng ngân hàng "
        "(\"khủng hoảng song hành\") hay không. Đối chiếu đúng loại nằm ở `laeven_valencia_currency_check.md` (bản 2018).",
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
        _table(a, {"country": "Nước", "lv_start": "L&V bắt đầu", "lv_end": "L&V kết thúc", "emp3_near": "Khởi phát EMP 3σ gần", "emp2_near": "Khởi phát EMP 2σ gần"}),
        "",
        "## Đợt EMP 3σ và khủng hoảng ngân hàng gần",
        "",
        _table(b, {"country": "Nước", "onset_month": "Khởi phát", "wave": "Làn sóng", "lv_start_near": "L&V bắt đầu gần"}),
        "",
    ]
    if len(outside):
        lines += ["## Khủng hoảng ngân hàng bắt đầu trước cửa sổ (không ghép)", "",
                  ", ".join(f"{r.country} {r.start}" for r in outside.itertuples()), ""]
    lines += ["Ngoài ra: L&V chỉ ghi năm; nhãn EMP của đồ án theo tháng; hai bên đo hai hiện tượng khác nhau, nên một đợt EMP không có khủng hoảng ngân hàng đi kèm "
              "không phải là sai nhãn.", ""]
    _write("laeven_valencia_check", a, b, lines)
    print("\n".join(lines[8:12]))
    print("Đã ghi reports/laeven_valencia_check.md và hai file .csv")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    cfg = settings()
    iso_by_name = {v["name_en"].lower(): k for k, v in cfg["countries"].items()}
    emp = pd.read_csv(ROOT / "reports" / "emp_episode_list.csv", encoding="utf-8-sig")
    run_currency(cfg, emp, iso_by_name)
    run_banking(cfg, emp, iso_by_name)


if __name__ == "__main__":
    main()
