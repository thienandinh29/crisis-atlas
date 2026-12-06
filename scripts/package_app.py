"""Đóng gói app thành một thư mục chạy độc lập (kèm dữ liệu đã xử lý), cho hai việc:

- public: bản triển khai công khai (Streamlit Community Cloud). KHÔNG có danh sách ca study
  (user_study/cases.csv, us1_tasks.csv) và đáp án, nên chế độ nghiên cứu báo thiếu file; chế độ tự do chạy đủ.
- study: bản dự phòng chạy trên máy (zip), có danh sách ca. Đáp án chỉ thêm khi gọi --with-keys.

Không tải hay tính lại gì: chỉ chép file đã có. Dữ liệu phải dựng trước bằng build_panel.py và build_analysis.py.

    uv run python scripts/package_app.py --profile public
    uv run python scripts/package_app.py --profile study --zip
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

CODE_DIRS = ["app", "src", "config", "reports"]
TOP_FILES = ["pyproject.toml", "uv.lock", "README.md", ".python-version"]
PROCESSED = ["force_spectrum.csv", "fx_reserves.csv", "labels.csv", "lift_rows.csv", "panel.csv", "pca_meta.json",
             "state_space_blind.csv", "state_space_historical.csv", "state_space_historical_percountry.csv"]
# Trang 8 (dữ liệu thiếu) đọc lại nguồn thô; trang 12 đọc dự trữ thô. File Laeven–Valencia không cần (trang 12 đọc reports/).
EXTERNAL = ["data_gpr_export.xls", "kaopen_2023.xls"]
STUDY_FILES = ["cases.csv", "us1_tasks.csv", "protocol_us1_us2.md"]
KEY_FILES = ["cases_key.csv", "us1_tasks_key.csv"]
IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", ".pytest_cache", ".ipynb_checkpoints")

STREAMLIT_CONFIG = """[server]
headless = true

[browser]
gatherUsageStats = false
"""


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


def _require(paths: list[Path]) -> None:
    missing = [str(p.relative_to(ROOT)) for p in paths if not p.exists()]
    if missing:
        sys.exit("Thiếu file, chưa đóng gói được:\n  " + "\n  ".join(missing)
                 + "\nDựng dữ liệu: uv run python scripts/build_panel.py rồi uv run python scripts/build_analysis.py")


def build(profile: str, with_keys: bool, out_root: Path) -> Path:
    if with_keys and profile != "study":
        sys.exit("--with-keys chỉ dùng với --profile study (bản public không bao giờ có đáp án).")
    processed = [ROOT / "data/processed" / f for f in PROCESSED]
    raw = sorted(p for p in (ROOT / "data/raw").glob("*.csv"))
    external = [ROOT / "data/external" / f for f in EXTERNAL]
    study = [ROOT / "user_study" / f for f in STUDY_FILES] if profile == "study" else []
    keys = [ROOT / "user_study" / f for f in KEY_FILES] if with_keys else []
    _require(processed + external + study + keys)
    if not raw:
        sys.exit("data/raw trống. Chạy: uv run python scripts/download_data.py")

    dest = out_root / f"crisis_atlas_{profile}"
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    for d in CODE_DIRS:
        shutil.copytree(ROOT / d, dest / d, ignore=IGNORE)
    for f in TOP_FILES:
        shutil.copy2(ROOT / f, dest / f)
    for sub, files in [("data/processed", processed), ("data/raw", raw), ("data/external", external)]:
        (dest / sub).mkdir(parents=True, exist_ok=True)
        for p in files:
            shutil.copy2(p, dest / sub / p.name)
    (dest / "data/interim").mkdir(parents=True, exist_ok=True)
    (dest / "user_study/responses").mkdir(parents=True, exist_ok=True)
    for p in study + keys:
        shutil.copy2(p, dest / "user_study" / p.name)

    # Streamlit Cloud cài từ requirements.txt; "-e ." giữ src/ tại chỗ để config.ROOT trỏ đúng thư mục gói.
    req = subprocess.run(["uv", "export", "--no-dev", "--no-hashes", "--format", "requirements-txt"],
                         cwd=ROOT, capture_output=True, text=True, check=True).stdout
    (dest / "requirements.txt").write_text(req, encoding="utf-8")
    (dest / ".streamlit").mkdir()
    (dest / ".streamlit/config.toml").write_text(STREAMLIT_CONFIG, encoding="utf-8")

    data_files = sorted(p for p in (dest / "data").rglob("*") if p.is_file())
    manifest = {
        "profile": profile,
        "with_keys": with_keys,
        "git_commit": _git("rev-parse", "--short", "HEAD"),
        "git_dirty": bool(_git("status", "--porcelain")),
        "packaged_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "data_sha256_16": {str(p.relative_to(dest)).replace("\\", "/"): _sha(p) for p in data_files},
        "user_study_files": sorted(p.name for p in (dest / "user_study").glob("*.*")),
    }
    (dest / "PACKAGE_MANIFEST.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    _check(dest, profile, with_keys)
    return dest


def _check(dest: Path, profile: str, with_keys: bool) -> None:
    """Chặn lỗi nguy hiểm nhất: đáp án hoặc phản hồi người tham gia lọt vào gói."""
    leaked = [p for p in dest.rglob("*") if p.name in KEY_FILES] if not with_keys else []
    leaked += [p for p in (dest / "user_study/responses").iterdir()]
    if profile == "public":
        leaked += [p for p in (dest / "user_study").glob("*.csv")]
    if leaked:
        shutil.rmtree(dest)
        sys.exit("Gói bị hủy, có file không được phép:\n  " + "\n  ".join(str(p) for p in leaked))


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--profile", choices=["public", "study"], required=True)
    ap.add_argument("--with-keys", action="store_true", help="kèm đáp án study (chỉ cho máy chạy study, không chia sẻ)")
    ap.add_argument("--zip", action="store_true", help="nén thêm thành dist/crisis_atlas_<profile>.zip")
    ap.add_argument("--out", type=Path, default=ROOT / "dist")
    a = ap.parse_args()
    dest = build(a.profile, a.with_keys, a.out)
    size = sum(p.stat().st_size for p in dest.rglob("*") if p.is_file()) / 1e6
    print(f"Đã đóng gói: {dest} ({size:.1f} MB)")
    if a.zip:
        z = shutil.make_archive(str(dest), "zip", root_dir=dest.parent, base_dir=dest.name)
        print(f"Zip: {z}")
    print(f"Chạy thử: cd {dest} ; uv run --no-dev streamlit run app/Home.py")


if __name__ == "__main__":
    main()
