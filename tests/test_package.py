"""Gói app (scripts/package_app.py): không lọt đáp án, có đủ dữ liệu, và mọi trang chạy được từ chính thư mục gói."""

import importlib.util
import json
import os
import subprocess
import sys

import pytest

from crisis_atlas.config import PROCESSED_DIR, ROOT

pytestmark = pytest.mark.skipif(not (PROCESSED_DIR / "force_spectrum.csv").exists(), reason="chưa dựng data/processed")

spec = importlib.util.spec_from_file_location("package_app", ROOT / "scripts/package_app.py")
pkg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pkg)


@pytest.fixture(scope="module")
def public(tmp_path_factory):
    return pkg.build("public", False, tmp_path_factory.mktemp("dist"))


def test_public_has_no_study_lists_keys_or_responses(public):
    names = {p.name for p in public.rglob("*")}
    assert not names & set(pkg.KEY_FILES)
    assert not list((public / "user_study").glob("*.csv"))
    assert not list((public / "user_study/responses").iterdir())


def test_public_ships_processed_data_matching_the_source(public):
    m = json.loads((public / "PACKAGE_MANIFEST.json").read_text(encoding="utf-8"))
    for f in pkg.PROCESSED:
        assert m["data_sha256_16"][f"data/processed/{f}"] == pkg._sha(PROCESSED_DIR / f)
    assert not list((public / "data/external").glob("*BANKING*"))  # file L&V không cần cho app
    assert "-e ." in (public / "requirements.txt").read_text(encoding="utf-8").splitlines()


def test_keys_refused_outside_study_profile(tmp_path):
    with pytest.raises(SystemExit):
        pkg.build("public", True, tmp_path)


PAGES = ["Home.py", *sorted(p.name for p in (ROOT / "app/pages").glob("*.py"))]

RUNNER = """
import sys
from streamlit.testing.v1 import AppTest
at = AppTest.from_file(sys.argv[1], default_timeout=300).run()
print("EXC" if at.exception else "OK", [e.value for e in at.exception][:1], [e.value for e in at.error][:1])
"""


@pytest.mark.parametrize("page", PAGES)
def test_every_page_runs_from_the_package(public, page):
    """Chạy trong tiến trình riêng với PYTHONPATH = src của gói, để config.ROOT trỏ vào gói chứ không vào repo."""
    path = public / "app" / page if page == "Home.py" else public / "app/pages" / page
    env = {**os.environ, "PYTHONPATH": str(public / "src"), "PYTHONIOENCODING": "utf-8"}
    r = subprocess.run([sys.executable, "-c", RUNNER, str(path)], check=False, cwd=public, env=env,
                       capture_output=True, text=True, encoding="utf-8", timeout=600)
    assert r.returncode == 0, r.stderr[-2000:]
    assert r.stdout.startswith("OK"), r.stdout


def test_package_root_is_the_package_not_the_repo(public):
    env = {**os.environ, "PYTHONPATH": str(public / "src"), "PYTHONIOENCODING": "utf-8"}
    out = subprocess.run([sys.executable, "-c", "from crisis_atlas.config import ROOT; print(ROOT)"], cwd=public,
                         env=env, capture_output=True, text=True, check=True).stdout.strip()
    assert out == str(public)
