"""Một lệnh tải toàn bộ dữ liệu: `uv run python scripts/download_data.py`.

Ghi vào data/raw/ (dạng dài, CSV) và data/external/ (GPR, Chinn–Ito), cùng
data/raw/MANIFEST.csv ghi lại nguồn, số dòng, thời điểm tải.
Chạy lại là ghi đè. Thêm `--only fred,wdi,bis,imf,external` để tải một phần.
"""

from __future__ import annotations

import argparse
import sys
from datetime import datetime

import pandas as pd

from crisis_atlas.config import EXTERNAL_DIR, RAW_DIR, settings, sources
from crisis_atlas.data import bis, fred, imf, manual, wdi

manifest: list[dict] = []
failed: list[str] = []


def save(df: pd.DataFrame, name: str, source: str, detail: str) -> None:
    path = RAW_DIR / f"{name}.csv"
    df.to_csv(path, index=False)
    manifest.append({
        "file": path.name, "source": source, "detail": detail, "rows": len(df),
        "first": df.iloc[:, 0].min() if len(df) else "", "last": df.iloc[:, 0].max() if len(df) else "",
        "downloaded": datetime.now().strftime("%Y-%m-%d %H:%M"),
    })
    print(f"  {name}: {len(df)} dòng")


def run_fred(src: dict) -> None:
    print("FRED")
    for name, spec in src["global"].items():
        if spec["source"] == "fred":
            save(fred.fetch(spec["series"], spec.get("agg")), name, "FRED", spec["series"])
    for iso, series in src["label_inputs"]["fx_fred_crosscheck"]["series"].items():
        df = fred.fetch(series, "mean")
        df.insert(0, "country", iso)
        save(df.drop(columns="country"), f"fx_fred_{iso}", "FRED", series)


def run_bis(src: dict) -> None:
    print("BIS")
    save(bis.fetch(src["global"]["usd_neer"]["key"]), "usd_neer", "BIS", "WS_EER " + src["global"]["usd_neer"]["key"])


def run_bis_cbs(countries: dict) -> None:
    print("BIS · yêu cầu ngắn hạn của ngân hàng (thay nợ ngắn hạn WDI)")
    parts = []
    for iso3, spec in countries.items():
        df = bis.short_term_claims(spec["iso2"])
        df.insert(0, "country", iso3)
        parts.append(df)
    save(pd.concat(parts, ignore_index=True)[["date", "country", "value"]],
         "bis_st_claims_usd", "BIS", "WS_CBS_PUB Q.S.5A.4R.F.I.A.U.TO1.A.<iso2>")


def run_wdi(src: dict, countries: list[str]) -> None:
    print("WDI")
    for group in ("exposure", "vulnerability", "resilience"):
        for name, spec in src[group].items():
            if spec["source"] == "wdi":
                try:
                    save(wdi.fetch(spec["series"], countries), f"wdi_{name}", "WDI", spec["series"])
                except RuntimeError as e:  # WDI hay trả 502 tạm thời: ghi lại và chạy tiếp
                    print(f"  LỖI {name}: {e}")
                    failed.append(name)


def run_imf(countries: list[str]) -> None:
    print("IMF")
    frames: dict[str, list[pd.DataFrame]] = {"imf_fx_eop": [], "imf_fx_avg": [], "imf_reserves_usd": []}
    for c in countries:
        for key, fn in (("imf_fx_eop", lambda c: imf.fx_rate(c, "EOP_RT")),
                        ("imf_fx_avg", lambda c: imf.fx_rate(c, "PA_RT")),
                        ("imf_reserves_usd", imf.reserves_usd)):
            df = fn(c)
            df.insert(0, "country", c)
            frames[key].append(df)
        print(f"  {c} ok")
    for key, parts in frames.items():
        df = pd.concat(parts, ignore_index=True)
        save(df[["date", "country", "value"]], key, "IMF", key)


def run_external() -> None:
    print("Excel công khai (GPR, Chinn–Ito)")
    for name, url in manual.download(EXTERNAL_DIR).items():
        manifest.append({"file": f"external/{name}", "source": "manual", "detail": url, "rows": "",
                         "first": "", "last": "", "downloaded": datetime.now().strftime("%Y-%m-%d %H:%M")})
        print(f"  {name}")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")  # console Windows mặc định cp1252
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="fred,bis,wdi,imf,external")
    parts = set(ap.parse_args().only.split(","))
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    src, cfg = sources(), settings()
    countries = list(cfg["countries"]) + list(cfg["illustrative_cases"])
    if "fred" in parts:
        run_fred(src)
    if "bis" in parts:
        run_bis(src)
    if "bis" in parts:
        run_bis_cbs({**cfg["countries"], **cfg["illustrative_cases"]})
    if "wdi" in parts:
        run_wdi(src, countries)
    if "imf" in parts:
        run_imf(countries)
    if "external" in parts:
        run_external()
    path = RAW_DIR / "MANIFEST.csv"
    new = pd.DataFrame(manifest)
    if path.exists():  # chạy từng phần (--only) thì giữ các dòng cũ của file không tải lại
        old = pd.read_csv(path)
        new = pd.concat([old[~old["file"].isin(new["file"])], new], ignore_index=True)
    new.sort_values("file").to_csv(path, index=False)
    print(f"Xong. Ghi lại ở {RAW_DIR / 'MANIFEST.csv'}")
    if failed:
        print(f"CHƯA TẢI ĐƯỢC: {', '.join(failed)}. Chạy lại lệnh này.")
        sys.exit(1)


if __name__ == "__main__":
    main()
