"""World Bank WDI qua file CSV tải hàng loạt (nhanh và ổn định hơn API JSON, vốn hay quá thời gian).

Mỗi chuỗi là một zip chứa CSV dạng rộng (một cột mỗi năm). Đọc thẳng trong bộ nhớ, không giải nén ra đĩa.
"""

from __future__ import annotations

import io
import zipfile

import pandas as pd

from .http import get

URL = "https://api.worldbank.org/v2/en/indicator/{series}"


def fetch(series: str, countries: list[str], start: int = 1990, end: int = 2024) -> pd.DataFrame:
    r = get(URL.format(series=series), params={"downloadformat": "csv"})
    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
        name = next(n for n in z.namelist() if n.startswith("API_") and n.endswith(".csv"))
        wide = pd.read_csv(io.BytesIO(z.read(name)), skiprows=4)
    wide = wide[wide["Country Code"].isin(countries)]
    year_cols = [c for c in wide.columns if c.isdigit() and start <= int(c) <= end]
    df = wide.melt(id_vars="Country Code", value_vars=year_cols, var_name="year", value_name="value")
    df = df.rename(columns={"Country Code": "country"}).dropna()
    df["year"] = df["year"].astype(int)
    return df.sort_values(["country", "year"]).reset_index(drop=True)
