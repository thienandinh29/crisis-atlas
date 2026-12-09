"""Mini user study: sơ đồ đối trọng 2 × 2 và danh sách ca (không có đáp án)."""

from __future__ import annotations

import pandas as pd

from crisis_atlas.config import ROOT, settings

INTERFACE_NAMES = {"A": "CRISIS ATLAS (Blind Replay)", "B": "Baseline (dashboard chuỗi thời gian)"}
INTERFACE_CODE = {"atlas": "A", "baseline": "B"}


def practice() -> dict:
    """Bài luyện tập cố định (config user_study.practice): giống nhau cho mọi người, không tính vào kết quả."""
    return settings()["user_study"]["practice"]


def is_practice(participant: str) -> bool:
    return str(participant).strip().upper() == str(practice()["code"]).upper()


def load_cases() -> pd.DataFrame | None:
    path = ROOT / "user_study" / "cases.csv"
    return pd.read_csv(path) if path.exists() else None


def plan(participant: str) -> list[tuple[str, str]] | None:
    """[(giao diện, bộ ca), (giao diện, bộ ca)] theo thứ tự làm của người tham gia; None nếu mã không có trong sơ đồ."""
    p = settings()["user_study"]["design"].get(participant.strip().upper())
    return None if p is None else [(a, b) for a, b in p]


def expected_set(participant: str, interface: str) -> str | None:
    """Bộ ca mà người này phải làm với giao diện `interface` ('atlas' hoặc 'baseline')."""
    pl = plan(participant)
    if pl is None:
        return None
    code = INTERFACE_CODE[interface]
    return next((s for i, s in pl if i == code), None)


def load_responses(folder=None, rescore: bool = True) -> pd.DataFrame | None:
    """Gộp CSV và giữ lần xuất hiện đầu tiên của mỗi câu trả lời theo thứ tự tên file.

    rescore: chấm lại US1 từ file đáp án (mặc định, app luôn dùng). Chỉ tắt trong test kiểm riêng phần tổng hợp."""
    folder = folder or ROOT / "user_study" / "responses"
    files = sorted(p for p in folder.glob("*.csv"))
    if not files:
        return None
    log = pd.concat([pd.read_csv(p, encoding="utf-8-sig").assign(file=p.name) for p in files], ignore_index=True)
    # Chỉ giữ dòng của người tham gia thật (mã trong sơ đồ P1–P8). Bỏ dòng luyện tập (P0) và dòng ở chế độ tự do (ô mã để trống),
    # ví dụ khi ai đó thử một ca trước khi bật chế độ nghiên cứu trong cùng phiên.
    code = log["participant"].fillna("").astype(str).str.strip().str.upper()
    keep = code.isin(set(settings()["user_study"]["design"]))
    log = log[keep].assign(participant=code[keep])
    if log.empty:
        return None
    if rescore:
        log = rescore_us1(log)
    return (log.assign(task_type=log["kind"].map(_task_type))
            .drop_duplicates(subset=["participant", "interface", "case", "task_type"], ignore_index=True)
            .drop(columns="task_type"))


def load_us1_key(path=None) -> pd.DataFrame | None:
    path = path or ROOT / "user_study" / "us1_tasks_key.csv"
    return pd.read_csv(path, encoding="utf-8-sig") if path.exists() else None


def rescore_us1(log: pd.DataFrame, key: pd.DataFrame | None = None) -> pd.DataFrame:
    """Chấm lại US1 từ file đáp án lúc tổng hợp, không tin điểm app đã ghi.

    App chạy trên máy không có file đáp án (ví dụ chạy nhầm thư mục) ghi điểm 0 dù chọn đúng. Có đáp án: tính lại số nước trùng
    (0–3) từ ba mã nước đã chọn ở cột mark. Không có đáp án: để trống điểm của US1 (không tính 0), để bảng không báo sai.
    """
    key = load_us1_key() if key is None else key
    log = log.copy()
    us1 = log["kind"] == "US1"
    if not us1.any():
        return log
    if "score" not in log:
        log["score"] = float("nan")
    log["score"] = log["score"].astype(float)
    log["correct"] = log["correct"].astype(object)
    if key is None:
        log.loc[us1, ["score", "correct"]] = [float("nan"), None]
        return log
    ans = {r.task: set(str(r.answer).split()) for r in key.itertuples()}
    for i in log.index[us1]:
        a = ans.get(log.at[i, "case"])
        s = float("nan") if a is None else float(len(set(str(log.at[i, "mark"]).split()) & a))
        log.at[i, "score"] = s
        log.at[i, "correct"] = None if a is None else s == 3
    return log


def _task_type(kind: str) -> str:
    return "US1" if kind == "US1" else "US2"


def summarize_responses(log: pd.DataFrame) -> pd.DataFrame:
    """Chỉ số MÔ TẢ theo loại nhiệm vụ × giao diện (không kiểm định thống kê; 8 người là quá ít)."""
    log = log.copy()
    log["task_type"] = log["kind"].map(_task_type)
    rows = []
    for (tt, iface), g in log.groupby(["task_type", "interface"]):
        scored = g if tt == "US1" else g[g["kind"] != "trong đợt"]
        rows.append({
            "Nhiệm vụ": tt, "Giao diện": INTERFACE_NAMES[INTERFACE_CODE[iface]], "Số người": g["participant"].nunique(),
            "Số câu": len(g),
            "Đúng (US2: tỷ lệ; US1: trung bình số nước/3)": round(scored["score"].mean(), 2) if tt == "US1" else round(scored["correct"].mean(), 2),
            "Thời gian trung vị (giây)": round(g["seconds"].median(), 1), "Độ tự tin trung bình (1–5)": round(g["confidence"].mean(), 1),
        })
    return pd.DataFrame(rows)


def plan_text(participant: str) -> str:
    if is_practice(participant):
        return "bài luyện tập (không tính điểm, không vào kết quả)"
    pl = plan(participant)
    if pl is None:
        return "Mã không có trong sơ đồ (P1–P8)."
    return " → ".join(f"phần {n + 1}: {INTERFACE_NAMES[i]} với bộ {s}" for n, (i, s) in enumerate(pl))
