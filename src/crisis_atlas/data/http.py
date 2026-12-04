"""HTTP helper có thử lại: FRED và vài nguồn khác thỉnh thoảng ngắt kết nối."""

from __future__ import annotations

import time

import requests

HEADERS = {"User-Agent": "Mozilla/5.0 (crisis-atlas student project)"}


def get(url: str, *, params: dict | None = None, accept: str | None = None,
        tries: int = 5, timeout: int = 90) -> requests.Response:
    headers = dict(HEADERS)
    if accept:
        headers["Accept"] = accept
    last: Exception | None = None
    for attempt in range(tries):
        try:
            r = requests.get(url, params=params, headers=headers, timeout=timeout)
            r.raise_for_status()
            return r
        except requests.RequestException as e:
            last = e
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"Không tải được {url}: {last}")
