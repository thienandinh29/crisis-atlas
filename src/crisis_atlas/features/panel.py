"""Bảng quốc gia–tháng: lực toàn cầu (G), phơi nhiễm (B), dễ tổn thương (V), chống chịu (R), ngoại lực hiệu dụng (E).

Quy ước thời gian: dòng của tháng t là thông tin có ở CUỐI tháng t.
- Chuỗi tháng (FRED, BIS, IMF, GPR): dùng giá trị của chính tháng t.
- Biến năm Y (kết thúc 12/Y): chỉ xuất hiện từ tháng (12/Y + độ trễ công bố), không nội suy ngược.
  Độ trễ lấy theo nguồn trong config/settings.yaml. Vì độ trễ >= 12 tháng, "biến phơi nhiễm
  lấy giá trị đã công bố ở kỳ trước" được thỏa tự nhiên.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from crisis_atlas.config import EXTERNAL_DIR, RAW_DIR, settings

# ---------------------------------------------------------------- đọc dữ liệu thô


def read_raw(name: str) -> pd.DataFrame:
    path = RAW_DIR / f"{name}.csv"
    if not path.exists():
        raise FileNotFoundError(f"Thiếu {path}. Chạy: uv run python scripts/download_data.py")
    df = pd.read_csv(path)
    if "date" in df:
        df["date"] = pd.to_datetime(df["date"])
    return df


def _wide(name: str) -> pd.DataFrame:
    """Chuỗi theo (date, country, value) -> bảng rộng date × country."""
    df = read_raw(name)
    return df.pivot(index="date", columns="country", values="value").sort_index()


# ---------------------------------------------------------------- biến năm dựng sẵn
# Mỗi hàm trả về bảng dài country, year, value (chưa áp độ trễ công bố).


def _wdi(name: str) -> pd.DataFrame:
    return read_raw(f"wdi_{name}")[["country", "year", "value"]]


def st_debt_to_reserves() -> pd.DataFrame:
    """Nợ ngoại ngắn hạn / dự trữ (%), theo năm.

    WDI (DT.DOD.DSTC.IR.ZS) nếu có. Nếu không (KOR, MYS, CHL): yêu cầu ≤1 năm của ngân hàng báo cáo
    BIS cuối năm / dự trữ IMF tháng 12. Định nghĩa BIS hẹp hơn và lệch ở ARG, THA, ZAF
    (reports/bis_vs_wdi.csv), nên cột `st_debt_src` ghi nguồn từng quan sát.
    """
    wdi = _wdi("st_debt_to_reserves").assign(src="WDI", prio=0)  # WDI được ưu tiên khi có cả hai
    bis = st_debt_to_reserves_bis().assign(src="BIS", prio=1)
    out = pd.concat([wdi, bis]).sort_values(["country", "year", "prio"])
    return out.drop_duplicates(["country", "year"])[["country", "year", "value", "src"]].reset_index(drop=True)


def st_debt_to_reserves_bis() -> pd.DataFrame:
    """Phiên bản chỉ dùng BIS cho mọi nước (kiểm tra độ nhạy: có/không dùng WDI)."""
    claims, res = read_raw("bis_st_claims_usd"), read_raw("imf_reserves_usd")
    q4 = claims[claims.date.dt.month == 12].assign(year=lambda d: d.date.dt.year)
    r4 = res[res.date.dt.month == 12].assign(year=lambda d: d.date.dt.year)
    j = q4.merge(r4, on=["country", "year"], suffixes=("_claims", "_res"))
    j["value"] = 100 * (j.value_claims * 1e6) / j.value_res  # claims: triệu USD; dự trữ IMF: USD
    return j[["country", "year", "value"]]


def net_fuel_imports_gdp() -> pd.DataFrame:
    """(nhập khẩu nhiên liệu − xuất khẩu nhiên liệu) / GDP; dương = nước nhập khẩu ròng."""
    parts = {n: _wdi(n).rename(columns={"value": n}) for n in
             ("fuel_imports_pct", "fuel_exports_pct", "merch_imports_usd", "merch_exports_usd", "gdp_usd")}
    m = None
    for d in parts.values():
        m = d if m is None else m.merge(d, on=["country", "year"], how="inner")
    m["value"] = ((m.fuel_imports_pct / 100 * m.merch_imports_usd
                   - m.fuel_exports_pct / 100 * m.merch_exports_usd) / m.gdp_usd)
    return m[["country", "year", "value"]]


def inflation() -> pd.DataFrame:
    """CPI (WDI); riêng ARG dùng lạm phát theo chỉ số giảm phát GDP vì không có CPI trước 2017."""
    cpi, defl = _wdi("inflation"), _wdi("inflation_deflator")
    return pd.concat([cpi[cpi.country != "ARG"], defl[defl.country == "ARG"]], ignore_index=True)


def credit_growth() -> pd.DataFrame:
    """Thay đổi năm của tín dụng tư nhân / GDP (điểm phần trăm GDP)."""
    c = _wdi("credit_private_gdp").sort_values(["country", "year"])
    c["value"] = c.groupby("country")["value"].diff()
    # chỉ giữ năm liền kề (tránh sai phân qua năm thiếu)
    c["gap"] = c.groupby("country")["year"].diff()
    return c[c.gap == 1][["country", "year", "value"]]


def chinn_ito() -> pd.DataFrame:
    """Mức mở cửa tài khoản vốn Chinn–Ito, thang 0 (đóng) đến 1 (mở hoàn toàn): cột `ka_open`.

    Không dùng cột `kaopen` (chuẩn hóa, từ −1,9 đến +2,3): nhân VIX với giá trị âm làm áp lực VIX
    của nước đóng cửa vốn đổi dấu, ngược với cơ chế "vốn rút nhanh nhất khỏi nước mở cửa vốn".
    Tên cột trong bảng vẫn là `chinn_ito_kaopen` để không phải đổi config.
    """
    ka = pd.read_excel(EXTERNAL_DIR / "kaopen_2023.xls")
    ka = ka.rename(columns={"ccode": "country", "ka_open": "value"})
    return ka.loc[ka["value"].notna(), ["country", "year", "value"]]


# ---------------------------------------------------------------- áp độ trễ công bố


def annual_to_monthly(annual: pd.DataFrame, months: pd.DatetimeIndex, lag_months: int) -> pd.DataFrame:
    """Biến năm Y chỉ có từ tháng (12/Y + lag_months). Trả về bảng rộng month × country.

    Tháng t lấy giá trị của năm Y mới nhất đã công bố; không có thì để NaN (không nội suy ngược).
    """
    out = {}
    for country, g in annual.groupby("country"):
        avail = pd.to_datetime(g["year"].astype(int).astype(str) + "-12-01") + pd.DateOffset(months=lag_months)
        s = pd.Series(g["value"].to_numpy(), index=avail).sort_index()
        s = s[~s.index.duplicated(keep="last")]
        out[country] = s.reindex(s.index.union(months)).ffill().reindex(months)
    return pd.DataFrame(out, index=months)


# ---------------------------------------------------------------- lực toàn cầu


def global_forces() -> pd.DataFrame:
    """Chuỗi tháng chung cho mọi nước, kèm các dạng biến đổi dùng trong ma trận kênh."""
    g = pd.concat({n: read_raw(n).set_index("date")["value"] for n in
                   ("fed_funds", "vix", "brent", "usd_neer")}, axis=1).sort_index()
    g.index = g.index.to_period("M").to_timestamp()
    g["d_fed_funds"] = g["fed_funds"].diff()
    g["dlog_usd_neer"] = np.log(g["usd_neer"]).diff()
    g["dlog_brent"] = np.log(g["brent"]).diff()
    # thay đổi 12 tháng: CHỈ để vẽ module 1 (dễ thấy sự tích tụ); ma trận kênh vẫn dùng thay đổi theo tháng ở trên
    g["d12_fed_funds"] = g["fed_funds"].diff(12)
    g["dlog12_usd_neer"] = np.log(g["usd_neer"]).diff(12)
    g["dlog12_brent"] = np.log(g["brent"]).diff(12)
    return g


def gpr_country(countries: list[str]) -> pd.DataFrame:
    x = pd.read_excel(EXTERNAL_DIR / "data_gpr_export.xls")
    x["month"] = pd.to_datetime(x["month"]).dt.to_period("M").dt.to_timestamp()
    return x.set_index("month")[[f"GPRC_{c}" for c in countries]].rename(columns=lambda c: c.replace("GPRC_", ""))


# ---------------------------------------------------------------- ghép bảng


def build_panel() -> pd.DataFrame:
    cfg = settings()
    countries = list(cfg["countries"]) + list(cfg["illustrative_cases"])
    start, end = pd.Timestamp(cfg["period"]["start"] + "-01"), pd.Timestamp(cfg["period"]["end"] + "-01")
    months = pd.date_range(start, end, freq="MS")
    lag = cfg["anti_leakage"]["annual_publication_lag_months"]

    g = global_forces()
    gpr = gpr_country(countries)

    st_debt_lag = max(lag["wdi"], lag["bis_composite"])  # chuỗi ghép WDI + BIS: lấy độ trễ lớn hơn
    annual = {  # tên cột: (bảng dài, độ trễ)
        "st_ext_debt_to_reserves": (st_debt_to_reserves(), st_debt_lag),
        "st_ext_debt_to_reserves_bis": (st_debt_to_reserves_bis(), st_debt_lag),  # chỉ BIS, cho độ nhạy
        "chinn_ito_kaopen": (chinn_ito(), lag["chinn_ito"]),
        "net_fuel_imports_signed": (net_fuel_imports_gdp(), lag["wdi"]),
        "credit_growth": (credit_growth(), lag["wdi"]),
        "inflation": (inflation(), lag["wdi"]),
        "current_account": (_wdi("current_account"), lag["wdi"]),
        "reserves_months_imports": (_wdi("reserves_months_imports"), lag["wdi"]),
    }

    # chuỗi tháng theo nước, có thêm các tháng trước start để tính trễ/chênh
    fx, rs = _wide(cfg["labels"]["emp"]["fx_series"]), _wide(cfg["labels"]["emp"]["reserves_series"])

    frames = []
    for c in countries:
        d = pd.DataFrame(index=months)
        d["country"] = c
        for col in ("fed_funds", "vix", "brent", "usd_neer", "d_fed_funds", "dlog_usd_neer", "dlog_brent"):
            d[col] = g[col].reindex(months)
        d["gpr_country"] = gpr[c].reindex(months) if c in gpr else np.nan
        for name, (tbl, lg) in annual.items():
            d[name] = annual_to_monthly(tbl[tbl.country == c], months, lg)[c] if (tbl.country == c).any() else np.nan
        d["st_debt_src"] = _st_debt_source(annual["st_ext_debt_to_reserves"][0], c, months, st_debt_lag)
        # biến thị trường dùng cho kiểm tra độ nhạy: chỉ dùng tháng <= t-1
        d["fx_chg_12m_lag1"] = (fx[c] / fx[c].shift(12) - 1).shift(1).reindex(months)
        d["reserves_chg_12m_lag1"] = (rs[c] / rs[c].shift(12) - 1).shift(1).reindex(months)
        frames.append(d)

    panel = pd.concat(frames).rename_axis("date").reset_index()

    # ma trận kênh truyền dẫn từ config: E = lực × phơi nhiễm (hoặc lực nếu exposure = null)
    for key, ch in cfg["transmission_channels"].items():
        panel[f"E_{key}"] = panel[ch["force"]] * (panel[ch["exposure"]] if ch["exposure"] else 1.0)
    return panel.sort_values(["country", "date"]).reset_index(drop=True)


def _st_debt_source(tbl: pd.DataFrame, country: str, months: pd.DatetimeIndex, lg: int) -> pd.Series:
    """Ghi nguồn (WDI hay BIS) của giá trị nợ ngắn hạn mà từng tháng đang dùng."""
    g = tbl[tbl.country == country]
    if g.empty:
        return pd.Series(np.nan, index=months, dtype=object)
    avail = pd.to_datetime(g["year"].astype(int).astype(str) + "-12-01") + pd.DateOffset(months=lg)
    s = pd.Series(g["src"].to_numpy(), index=avail).sort_index()
    s = s[~s.index.duplicated(keep="last")]
    return s.reindex(s.index.union(months)).ffill().reindex(months)


# ---------------------------------------------------------------- phổ lực toàn cầu (module 1)

SPECTRUM_FORCES = {  # cột -> (nhãn hiển thị, cột nguồn)
    "fed": ("Lãi suất Fed (Δ 12 tháng, điểm %)", "d12_fed_funds"),
    "usd": ("Sức mạnh USD (Δlog 12 tháng NEER)", "dlog12_usd_neer"),
    "vix": ("VIX (mức)", "vix"),
    "oil": ("Giá dầu Brent (Δlog 12 tháng)", "dlog12_brent"),
    "gpr": ("Rủi ro địa chính trị (GPR toàn cầu)", "gpr_global"),
}


def force_spectrum() -> pd.DataFrame:
    """5 lực toàn cầu theo tháng: giá trị thô `raw_*` và z-score `z_*` (chuẩn hóa trên toàn lịch sử, chế độ Historical)."""
    cfg = settings()
    months = pd.date_range(cfg["period"]["start"] + "-01", cfg["period"]["end"] + "-01", freq="MS")
    g = global_forces()
    x = pd.read_excel(EXTERNAL_DIR / "data_gpr_export.xls")
    x["month"] = pd.to_datetime(x["month"]).dt.to_period("M").dt.to_timestamp()
    g["gpr_global"] = x.set_index("month")["GPR"]
    out = pd.DataFrame(index=months)
    for key, (_, col) in SPECTRUM_FORCES.items():
        raw = g[col].reindex(months)
        out[f"raw_{key}"] = raw
        out[f"z_{key}"] = (raw - raw.mean()) / raw.std()
    return out.rename_axis("date").reset_index()


def fx_reserves() -> pd.DataFrame:
    """Tỷ giá nội tệ/USD và dự trữ (USD) cuối tháng của 12 nước chính, trong cửa sổ nghiên cứu (cho module 5)."""
    cfg = settings()
    emp = cfg["labels"]["emp"]
    start, end = pd.Timestamp(cfg["period"]["start"] + "-01"), pd.Timestamp(cfg["period"]["end"] + "-01")
    fx, rs = _wide(emp["fx_series"]), _wide(emp["reserves_series"])
    out = []
    for c in cfg["countries"]:
        d = pd.DataFrame({"fx": fx[c], "reserves": rs[c]}).loc[start:end]
        d["country"] = c
        out.append(d.rename_axis("date").reset_index())
    return pd.concat(out, ignore_index=True)[["date", "country", "fx", "reserves"]]
