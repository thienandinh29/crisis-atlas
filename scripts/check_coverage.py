"""Cổng 1: kiểm tra độ phủ dữ liệu theo nước × biến.

    uv run python scripts/check_coverage.py

Đọc data/raw/ và data/external/, ghi:
  reports/coverage_long.csv   mỗi dòng một cặp (nước, biến)
  reports/coverage_summary.md các ma trận tóm tắt để chốt mốc bắt đầu và danh sách nước
"""

from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from crisis_atlas.config import EXTERNAL_DIR, RAW_DIR, ROOT, settings

REPORTS = ROOT / "reports"
WIN_START, WIN_END = pd.Timestamp("1995-01-01"), pd.Timestamp("2024-12-01")
MONTHS = pd.date_range(WIN_START, WIN_END, freq="MS")
YEARS = list(range(1995, 2025))

# (tên file raw, nhãn hiển thị)
MONTHLY_BY_COUNTRY = {
    "imf_fx_eop": "Tỷ giá cuối kỳ (IMF)",
    "imf_fx_avg": "Tỷ giá TB kỳ (IMF)",
    "imf_reserves_usd": "Dự trữ tháng (IMF)",
}
ANNUAL_WDI = {
    "wdi_st_debt_to_reserves": "Nợ NH/dự trữ % (WDI)",
    "wdi_st_ext_debt": "Nợ NN ngắn hạn USD (WDI)",
    "wdi_reserves_usd_annual": "Dự trữ năm USD (WDI)",
    "wdi_fuel_imports_pct": "Nhiên liệu % NK (WDI)",
    "wdi_fuel_exports_pct": "Nhiên liệu % XK (WDI)",
    "wdi_credit_private_gdp": "Tín dụng tư/GDP (WDI)",
    "wdi_credit_private_gdp_alt": "Tín dụng tư/GDP alt (WDI)",
    "wdi_inflation": "Lạm phát (WDI)",
    "wdi_inflation_deflator": "Lạm phát deflator (WDI)",
    "wdi_current_account": "CA/GDP (WDI)",
    "wdi_reserves_months_imports": "Dự trữ tháng NK (WDI)",
}
GLOBAL_MONTHLY = {"fed_funds": "Lãi suất Fed", "vix": "VIX", "brent": "Giá dầu Brent",
                  "usd_neer": "NEER USD (BIS)"}


def read_raw(name: str) -> pd.DataFrame | None:
    p = RAW_DIR / f"{name}.csv"
    return pd.read_csv(p) if p.exists() else None


def monthly_stats(dates: pd.Series) -> dict:
    d = pd.to_datetime(dates).dt.to_period("M").dt.to_timestamp()
    d = d[(d >= WIN_START) & (d <= WIN_END)].drop_duplicates().sort_values()
    if d.empty:
        return {"first": "", "last": "", "n_obs": 0, "n_expected": len(MONTHS), "pct": 0.0, "max_gap": len(MONTHS)}
    inside = MONTHS[(MONTHS >= d.min()) & (MONTHS <= d.max())]
    present = set(d)
    run = gap = 0
    for m in inside:
        run = 0 if m in present else run + 1
        gap = max(gap, run)
    return {"first": d.min().strftime("%Y-%m"), "last": d.max().strftime("%Y-%m"), "n_obs": len(d),
            "n_expected": len(MONTHS), "pct": round(100 * len(d) / len(MONTHS), 1), "max_gap": gap}


def annual_stats(years: pd.Series) -> dict:
    y = sorted({int(v) for v in years if WIN_START.year <= int(v) <= WIN_END.year})
    if not y:
        return {"first": "", "last": "", "n_obs": 0, "n_expected": len(YEARS), "pct": 0.0, "max_gap": len(YEARS)}
    run = gap = 0
    for yr in range(y[0], y[-1] + 1):
        run = 0 if yr in y else run + 1
        gap = max(gap, run)
    return {"first": y[0], "last": y[-1], "n_obs": len(y), "n_expected": len(YEARS),
            "pct": round(100 * len(y) / len(YEARS), 1), "max_gap": gap}


QUARTERS = pd.date_range("1995-03-01", "2024-12-01", freq="QS-MAR")  # tháng cuối mỗi quý


def quarterly_stats(dates: pd.Series) -> dict:
    d = pd.to_datetime(dates)
    d = d[(d >= WIN_START) & (d <= WIN_END)].drop_duplicates().sort_values()
    n_exp = len(QUARTERS)  # 1995-Q1 .. 2024-Q4 = 120 quý (BIS báo cáo nửa năm một lần trước 2000)
    if d.empty:
        return {"first": "", "last": "", "n_obs": 0, "n_expected": n_exp, "pct": 0.0, "max_gap": n_exp}
    present = set(d)
    run = gap = 0
    for m in pd.date_range(d.min(), d.max(), freq="3MS"):
        run = 0 if m in present else run + 1
        gap = max(gap, run)
    return {"first": d.min().strftime("%Y-%m"), "last": d.max().strftime("%Y-%m"), "n_obs": len(d),
            "n_expected": n_exp, "pct": round(100 * len(d) / n_exp, 1), "max_gap": gap}


def st_debt_final() -> pd.DataFrame | None:
    """Nợ ngắn hạn/dự trữ theo năm: WDI nếu có, nếu không thì yêu cầu ≤1 năm của ngân hàng BIS / dự trữ IMF cuối năm."""
    wdi_r, bis_c, res = read_raw("wdi_st_debt_to_reserves"), read_raw("bis_st_claims_usd"), read_raw("imf_reserves_usd")
    if wdi_r is None or bis_c is None or res is None:
        return None
    bis_c["date"], res["date"] = pd.to_datetime(bis_c["date"]), pd.to_datetime(res["date"])
    q4 = bis_c[bis_c.date.dt.month == 12].copy()
    q4["year"] = q4.date.dt.year
    r4 = res[res.date.dt.month == 12].copy()
    r4["year"] = r4.date.dt.year
    j = q4.merge(r4, on=["country", "year"], suffixes=("_claims", "_res"))
    j["value"] = 100 * (j.value_claims * 1e6) / j.value_res  # claims: triệu USD; dự trữ IMF: USD
    out = pd.concat([wdi_r.assign(src="WDI"), j[["country", "year", "value"]].assign(src="BIS")])
    return out.sort_values(["country", "year", "src"]).drop_duplicates(["country", "year"]).reset_index(drop=True)


def inflation_final() -> pd.DataFrame | None:
    cpi, defl = read_raw("wdi_inflation"), read_raw("wdi_inflation_deflator")
    if cpi is None or defl is None:
        return None
    arg = defl[defl.country == "ARG"]
    return pd.concat([cpi[cpi.country != "ARG"], arg])


def net_fuel_imports_gdp() -> pd.DataFrame | None:
    names = ["wdi_fuel_imports_pct", "wdi_fuel_exports_pct", "wdi_merch_imports_usd",
             "wdi_merch_exports_usd", "wdi_gdp_usd"]
    dfs = [read_raw(n) for n in names]
    if any(d is None for d in dfs):
        return None
    m = None
    for n, d in zip(names, dfs, strict=True):
        d = d.rename(columns={"value": n})
        m = d if m is None else m.merge(d, on=["country", "year"], how="inner")
    m["value"] = ((m.wdi_fuel_imports_pct / 100 * m.wdi_merch_imports_usd
                   - m.wdi_fuel_exports_pct / 100 * m.wdi_merch_exports_usd) / m.wdi_gdp_usd)
    return m[["country", "year", "value"]]


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    REPORTS.mkdir(exist_ok=True)
    cfg = settings()
    countries = list(cfg["countries"]) + list(cfg["illustrative_cases"])
    rows: list[dict] = []

    def add(country: str, var: str, label: str, freq: str, stats: dict) -> None:
        rows.append({"country": country, "variable": var, "label": label, "freq": freq, **stats})

    # 1. Chuỗi toàn cầu
    for name, label in GLOBAL_MONTHLY.items():
        df = read_raw(name)
        add("ALL", name, label, "M", monthly_stats(df["date"]) if df is not None else
            {"first": "", "last": "", "n_obs": 0, "n_expected": len(MONTHS), "pct": 0.0, "max_gap": len(MONTHS)})

    # 2. Tháng, theo nước
    for name, label in MONTHLY_BY_COUNTRY.items():
        df = read_raw(name)
        for c in countries:
            sub = df[df.country == c] if df is not None else pd.DataFrame(columns=["date"])
            add(c, name, label, "M", monthly_stats(sub["date"]))

    # 3. GPR theo nước
    gpr_path = EXTERNAL_DIR / "data_gpr_export.xls"
    gpr = pd.read_excel(gpr_path) if gpr_path.exists() else None
    for c in countries:
        col = f"GPRC_{c}"
        if gpr is not None and col in gpr:
            add(c, "gpr_country", "GPR nước", "M", monthly_stats(gpr.loc[gpr[col].notna(), "month"]))
        else:
            add(c, "gpr_country", "GPR nước", "M", monthly_stats(pd.Series([], dtype="datetime64[ns]")))

    # 4. Năm, theo nước (WDI + dẫn xuất + Chinn–Ito)
    for name, label in ANNUAL_WDI.items():
        df = read_raw(name)
        for c in countries:
            sub = df[df.country == c] if df is not None else pd.DataFrame(columns=["year"])
            add(c, name, label, "A", annual_stats(sub["year"]))
    nf = net_fuel_imports_gdp()
    for c in countries:
        sub = nf[nf.country == c] if nf is not None else pd.DataFrame(columns=["year"])
        add(c, "net_fuel_imports_gdp", "NK ròng nhiên liệu/GDP (tính)", "A", annual_stats(sub["year"]))
    bc = read_raw("bis_st_claims_usd")
    for c in countries:
        sub = bc[bc.country == c] if bc is not None else pd.DataFrame(columns=["date"])
        add(c, "bis_st_claims_usd", "Yêu cầu NH ≤1 năm (BIS)", "Q", quarterly_stats(sub["date"]))
    for name, label, fn in (("st_debt_final", "Nợ NH/dự trữ: dùng cuối (WDI, thiếu thì BIS)", st_debt_final),
                            ("inflation_final", "Lạm phát: dùng cuối (CPI; ARG deflator)", inflation_final)):
        df = fn()
        for c in countries:
            sub = df[df.country == c] if df is not None else pd.DataFrame(columns=["year"])
            add(c, name, label, "A", annual_stats(sub["year"]))
    ka_path = EXTERNAL_DIR / "kaopen_2023.xls"
    ka = pd.read_excel(ka_path) if ka_path.exists() else None
    for c in countries:
        sub = ka[(ka.ccode == c) | (ka.cn == c)] if ka is not None else pd.DataFrame(columns=["year"])
        add(c, "kaopen", "Chinn–Ito (Excel)", "A", annual_stats(sub.loc[sub.kaopen.notna(), "year"]
                                                                 if len(sub) else sub["year"]))

    long = pd.DataFrame(rows)
    long.to_csv(REPORTS / "coverage_long.csv", index=False, encoding="utf-8-sig")

    # --- Tóm tắt Markdown
    out = ["# Độ phủ dữ liệu (cổng 1)\n", f"Cửa sổ kiểm tra: {WIN_START:%Y-%m} → {WIN_END:%Y-%m} "
           f"({len(MONTHS)} tháng, {len(YEARS)} năm).\n"]

    g = long[long.country == "ALL"][["label", "first", "last", "pct", "max_gap"]]
    out += ["## Chuỗi toàn cầu (tháng)\n", g.to_markdown(index=False), ""]

    m = long[(long.freq == "M") & (long.country != "ALL")]
    out += ["## Tháng · bắt đầu từ (YYYY-MM) | % tháng có dữ liệu trong cửa sổ\n"]
    first = m.pivot(index="country", columns="label", values="first").reindex(countries)
    pct = m.pivot(index="country", columns="label", values="pct").reindex(countries)
    out += ["**Tháng đầu tiên có dữ liệu**\n", first.to_markdown(), "", "**% tháng có dữ liệu**\n", pct.to_markdown(), ""]

    q = long[long.freq == "Q"]
    out += ["## Quý · yêu cầu ngắn hạn của ngân hàng BIS (120 quý 1995-Q1 → 2024-Q4)\n",
            q[["country", "first", "last", "n_obs", "pct", "max_gap"]].set_index("country").reindex(countries).to_markdown(), ""]

    a = long[long.freq == "A"]
    first_a = a.pivot(index="country", columns="label", values="first").reindex(countries)
    pct_a = a.pivot(index="country", columns="label", values="pct").reindex(countries)
    out += ["## Năm · năm đầu tiên có dữ liệu\n", first_a.to_markdown(), "",
            "## Năm · % năm có dữ liệu (1995–2024)\n", pct_a.to_markdown(), ""]

    # --- Đề xuất cho cổng 1: tháng đầu tiên có CẢ tỷ giá lẫn dự trữ (nhãn EMP cần cả hai)
    out += ["## Điều kiện nhãn EMP: tháng đầu tiên có cả tỷ giá lẫn dự trữ, và độ liền mạch\n"]
    verdict = []
    for c in countries:
        fx = m[(m.country == c) & (m.variable == "imf_fx_eop")].iloc[0]
        rs = m[(m.country == c) & (m.variable == "imf_reserves_usd")].iloc[0]
        both_first = max(fx["first"] or "9999-99", rs["first"] or "9999-99")
        verdict.append({"country": c, "tỷ giá từ": fx["first"], "dự trữ từ": rs["first"],
                        "cả hai từ": both_first if both_first != "9999-99" else "",
                        "khoảng trống dài nhất (tháng) tỷ giá/dự trữ": f"{fx['max_gap']}/{rs['max_gap']}",
                        "đủ từ 1995?": "có" if both_first <= "1995-01" else
                        ("từ 2000" if both_first <= "2000-01" else "muộn hơn 2000")})
    out += [pd.DataFrame(verdict).to_markdown(index=False), ""]

    (REPORTS / "coverage_summary.md").write_text("\n".join(out), encoding="utf-8")
    print(f"Đã ghi {REPORTS / 'coverage_long.csv'} và {REPORTS / 'coverage_summary.md'}")

    # Đối chiếu BIS với WDI (nợ ngắn hạn): chỉ ở nước có cả hai
    wdi_d, bis_c = read_raw("wdi_st_ext_debt"), read_raw("bis_st_claims_usd")
    if wdi_d is not None and bis_c is not None:
        bis_c["date"] = pd.to_datetime(bis_c["date"])
        q4 = bis_c[bis_c.date.dt.month == 12].assign(year=lambda d: d.date.dt.year)
        j = wdi_d.merge(q4, on=["country", "year"], suffixes=("_wdi", "_bis"))
        j["bis_over_wdi"] = j.value_bis * 1e6 / j.value_wdi  # BIS: triệu USD; WDI: USD
        cmp_ = j.groupby("country").agg(n=("year", "size"), tỉ_lệ_BIS_trên_WDI_trung_vị=("bis_over_wdi", "median"),
                                        tương_quan_mức=("value_wdi", lambda x: np.nan)).reset_index()
        cmp_["tương_quan_mức"] = [j[j.country == c][["value_wdi", "value_bis"]].corr().iloc[0, 1] for c in cmp_.country]
        cmp_.round(3).to_csv(REPORTS / "bis_vs_wdi.csv", index=False, encoding="utf-8-sig")
        print("\nĐối chiếu nợ ngắn hạn: BIS (ngân hàng, ≤1 năm) vs WDI (cuối năm), nước có cả hai")
        print(cmp_.round(3).to_string(index=False))

    # Đối chiếu IMF với FRED (7 nước có chuỗi FRED)
    imf_fx = read_raw("imf_fx_avg")
    if imf_fx is not None:
        print("\nĐối chiếu tỷ giá TB tháng: IMF vs FRED (|chênh| tương đối trung vị, số tháng chung)")
        for c in ["THA", "KOR", "MYS", "IND", "BRA", "MEX", "ZAF"]:
            f = read_raw(f"fx_fred_{c}")
            if f is None:
                continue
            j = imf_fx[imf_fx.country == c].merge(f, on="date", suffixes=("_imf", "_fred"))
            if len(j):
                d = (j.value_imf / j.value_fred - 1).abs()
                print(f"  {c}: n={len(j)}, median={np.nanmedian(d):.4%}, max={np.nanmax(d):.2%}")


if __name__ == "__main__":
    main()
