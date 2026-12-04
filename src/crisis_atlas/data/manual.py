"""Hai file Excel công khai (GPR, Chinn–Ito) tải thẳng về data/external/."""

from __future__ import annotations

from pathlib import Path

from .http import get

FILES = {
    "data_gpr_export.xls": "https://www.matteoiacoviello.com/gpr_files/data_gpr_export.xls",
    "kaopen_2023.xls": "https://web.pdx.edu/~ito/kaopen_2023.xls",
}


def download(dest: Path) -> dict[str, str]:
    dest.mkdir(parents=True, exist_ok=True)
    out = {}
    for name, url in FILES.items():
        (dest / name).write_bytes(get(url).content)
        out[name] = url
    return out
