"""Nội dung bản nháp báo cáo v2 (docs/01_Bao_cao_do_an_v2.docx), do scripts/make_docs.py gọi.

Mọi con số lấy thẳng từ reports/*.csv, reports/*.md và config/settings.yaml lúc dựng file, nên báo cáo không lệch với kết quả đã chốt.
Chỗ nào chưa thể viết (kết quả user study, đối chiếu Laeven & Valencia, tên và link) được đánh dấu [CẦN ĐIỀN] màu đỏ.
Phần mô tả tài liệu tham khảo (chương 2) viết từ hiểu biết chung, chưa đối chiếu từng bài với bản gốc: xem dolater.md.

`mk` là không gian tên các hàm dựng Word của make_docs.py (new_doc, para, table, ...), truyền vào để tránh import vòng.
"""

from __future__ import annotations

import re
from pathlib import Path

import pandas as pd
import yaml
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
RED = RGBColor(0xB0, 0x30, 0x30)
MINUS = "−"  # dấu trừ đúng, khớp với bảng của reports/


def _csv(name: str, **kw) -> pd.DataFrame:
    return pd.read_csv(REPORTS / name, encoding="utf-8-sig", **kw)


def _num(x: float, d: int = 2, sign: bool = False) -> str:
    s = f"{x:+.{d}f}" if sign else f"{x:.{d}f}"
    return s.replace("-", MINUS).replace(".", ",")


def todo(doc, text: str):
    """Chỗ người làm đồ án phải điền: chữ đậm màu đỏ, dễ tìm bằng Ctrl+F "CẦN ĐIỀN"."""
    p = doc.add_paragraph()
    r = p.add_run(f"[CẦN ĐIỀN] {text}")
    r.bold = True
    r.font.size = Pt(11)
    r.font.color.rgb = RED
    return p


class Results:
    """Các con số đã chốt, đọc từ reports/ và config."""

    def __init__(self):
        self.summary = _csv("ablation_summary.csv")
        self.boot = _csv("ablation_bootstrap.csv")
        self.by_wave = _csv("ablation_by_wave.csv")
        self.episodes = _csv("emp_episode_list.csv")
        self.params = _csv("emp_params.csv")
        # đối chiếu với L&V theo năm; None nếu chưa chạy scripts/compare_laeven_valencia.py (hoặc chưa có file tải tay)
        def opt(name):
            return _csv(name, dtype=str).fillna("") if (REPORTS / name).exists() else None

        self.lv, self.lv_emp = opt("laeven_valencia_check.csv"), opt("laeven_valencia_check_emp.csv")  # bản 2026: khủng hoảng ngân hàng
        self.lvc, self.lvc_emp = opt("laeven_valencia_currency_check.csv"), opt("laeven_valencia_currency_check_emp.csv")  # bản 2018: tiền tệ
        self.cfg = yaml.safe_load((ROOT / "config" / "settings.yaml").read_text(encoding="utf-8"))
        pca = (REPORTS / "pca_summary.md").read_text(encoding="utf-8")
        self.pc12 = float(re.search(r"PC1\+PC2 = ([\d.]+)%", pca).group(1))
        self.trust = float(re.search(r"\*\*(0\.\d+)\*\* \(1 là hoàn hảo\)", pca).group(1))
        known = (REPORTS / "known_episodes_check.md").read_text(encoding="utf-8")
        self.known3 = re.search(r"\*\*3σ:\*\* khớp (\d+)/(\d+)", known).groups()
        self.known2 = re.search(r"\*\*2σ:\*\* khớp (\d+)/(\d+)", known).groups()

    def row(self, space, mode, label="3s", strict=False, rule="onset") -> pd.Series:
        s = self.summary
        r = s[(s.space == space) & (s["mode"] == mode) & (s.label == label) & (s.strict == strict) & (s.rule == rule)]
        assert len(r) == 1, (space, mode, label, strict, rule)
        return r.iloc[0]

    def diff(self, *a, **k) -> float:
        return float(self.row(*a, **k)["diff"])

    def ci(self, mode, cluster, pair, label="3s", strict=False, rule="onset"):
        b = self.boot
        r = b[(b["mode"] == mode) & (b.cluster == cluster) & (b.pair == pair) & (b.label == label) & (b.strict == strict) & (b.rule == rule)]
        assert len(r) == 1, (mode, cluster, pair)
        r = r.iloc[0]
        return float(r.diff_point), float(r.ci_lo), float(r.ci_hi)

    def ci_text(self, mode, cluster, pair) -> str:
        p, lo, hi = self.ci(mode, cluster, pair)
        return f"{_num(p, 2, True)} [{_num(lo, 2, True)}; {_num(hi, 2, True)}]"

    def n_episodes(self, label: str) -> int:
        """Số đợt có khởi phát trong cửa sổ nghiên cứu (từ 1995-01)."""
        e = self.episodes
        return int(((e.threshold == label) & (e.onset_month >= self.cfg["period"]["start"])).sum())


def build(path: Path, mk) -> None:
    R = Results()
    cfg = R.cfg
    doc = mk.new_doc()
    mk.title_page(doc, "CRISIS ATLAS", mk.SUBTITLE,
                  [mk.COURSE, "Sinh viên thực hiện: ……………………", "Giảng viên hướng dẫn: ……………………",
                   "Link app: ……  ·  Repo: ……  ·  Video demo: ……", "Tháng …/2026"])
    mk.add_toc(doc)
    H1 = lambda t: doc.add_paragraph(t, style="Heading 1")
    H2 = lambda t: doc.add_paragraph(t, style="Heading 2")
    P = lambda t: mk.para(doc, t)
    n3, n2 = R.n_episodes("3σ"), R.n_episodes("2σ")
    per = cfg["period"]
    h_cb = R.diff("C", "historical") - R.diff("B", "historical")
    h_db = R.diff("D", "historical") - R.diff("B", "historical")

    mk.note(doc, "Bản nháp v2. Phần đã viết dựa trên kết quả đã chốt; chữ đỏ [CẦN ĐIỀN] là chỗ chỉ bạn điền được. Các mục gắn "
                 "\"rubric x.y\" đối chiếu với docs/rubric_mapping.md. Bạn nên đọc và viết lại bằng giọng của mình.")

    # ------------------------------------------------------------------ tóm tắt
    H1("Tóm tắt")
    P("CRISIS ATLAS là hệ thống trực quan tương tác gồm năm module liên kết, mô tả 12 nền kinh tế mới nổi "
      f"({', '.join(mk.COUNTRIES)}) đã di chuyển thế nào trong một không gian trạng thái chung từ 1995 đến 2024 (360 tháng), và "
      "ngoại lực toàn cầu (lãi suất Fed, đồng USD, VIX, giá dầu, rủi ro địa chính trị) tích tụ ra sao trước các đợt áp lực ngoại hối. "
      f"Nhãn là chỉ số áp lực ngoại hối (EMP) với ngưỡng 3σ tính riêng từng nước, cho {n3} đợt khởi phát trong cửa sổ nghiên cứu; "
      "2σ chỉ dùng cho phân tích độ nhạy. Ngoại lực được tách theo năm kênh truyền dẫn, mỗi lực chỉ nhân với một biến phơi nhiễm. "
      "Chế độ Blind Replay chuẩn hóa và PCA đến hết 2005 rồi đóng băng, che mọi thông tin sau tháng đang xem.")
    P(f"Kết quả mô tả: bản chiếu PCA 2D giữ {_num(R.pc12, 1)}% phương sai (độ tin cậy {_num(R.trust)}), tháng tiền khủng hoảng chồng lấn "
      "tháng bình thường. Khi so các cách biểu diễn bằng Neighborhood Lift, ngoại lực hiệu dụng (C) tách tháng tiền khủng hoảng tốt hơn "
      f"chỉ báo nội tại (B) ở chế độ historical (C {MINUS} B {_num(h_cb, 2, True)}, khoảng bootstrap nằm trên 0), còn ở chế độ blind mọi khoảng "
      "đều chứa 0. Không có kết luận dự báo. Kết quả mini user study 8 người, so với dashboard chuỗi thời gian:")
    todo(doc, "điền 1–2 câu kết quả user study (độ chính xác, thời gian, độ tự tin; chỉ mô tả).")

    # ------------------------------------------------------------------ chương 1
    H1("Chương 1. Giới thiệu")
    H2("1.1. Bối cảnh và động lực")
    P("Khủng hoảng tiền tệ ở các nền kinh tế mới nổi thường được theo dõi qua từng chuỗi thời gian: tỷ giá, dự trữ ngoại hối, lạm phát, "
      "cán cân vãng lai. Với 12 nước và nhiều biến, người xem phải mở hàng chục biểu đồ rời rạc và tự ghép chúng lại để trả lời câu hỏi "
      "\"nền kinh tế này đã ở đâu trước khi chịu áp lực\". Cách xem đó cũng khó tách phần do ngoại lực toàn cầu (chu kỳ tài chính toàn cầu, "
      "Rey 2015) khỏi phần do điểm yếu riêng của từng nước.")
    P("Đồ án đề xuất xem mỗi nước ở mỗi tháng như một điểm trên một bản đồ chung, và xem ngoại lực qua đúng kênh truyền dẫn tới từng nước. "
      "Khủng hoảng khi đó hiện thành vùng, quỹ đạo và dấu vân tay mà người xem nhìn là thấy.")
    H2("1.2. Câu hỏi nghiên cứu")
    P("**Câu hỏi trung tâm:** Trước khi sụp đổ, các nền kinh tế đã ở đâu, và ngoại lực đã đẩy chúng tới đó như thế nào?")
    mk.bullets(doc, [
        "**Q1 Ngoại lực:** Áp lực toàn cầu tích tụ thế nào trước mỗi làn sóng, và nước nào chịu tác động nặng hơn vì phơi nhiễm cao hơn?",
        "**Q2 Hình học:** Trạng thái tiền khủng hoảng có tụ lại thành vùng riêng không; các làn sóng 1997, 2008, 2013, 2018, 2020, "
        "2022 giống hay khác nhau?",
        "**Q3 Diễn giải:** Bản đồ trạng thái kèm Blind Replay có giúp nhận ra bất ổn nhanh và đúng hơn biểu đồ chuỗi thời gian thông thường không?",
    ])
    H2("1.3. Đóng góp")
    mk.bullets(doc, [
        "Ngoại lực tách theo kênh truyền dẫn: mỗi lực toàn cầu chỉ nhân với đúng một biến phơi nhiễm.",
        "Bản đồ trạng thái PCA theo tháng kèm Neighborhood Lift, đo một vùng nguy hiểm hơn tỷ lệ nền bao nhiêu lần.",
        "Đối tượng tương tự là giai đoạn lịch sử cụ thể, gọi tên được, thay vì ô trên lưới hay cụm quốc gia.",
        "Chế độ Blind Replay không rò rỉ tương lai, kèm mini user study so với dashboard chuỗi thời gian.",
    ])
    P("Mức mới của sự kết hợp này ở cấp công bố khoa học cần một tổng quan tài liệu có hệ thống mới xác nhận được; đồ án chỉ nêu định vị (mục 2.4).")
    H2("1.4. Phạm vi và cấu trúc báo cáo")
    P("Đồ án chỉ **mô tả**: cho thấy đồng biến động và trình tự thời gian, không chứng minh quan hệ nhân quả và không tuyên bố khả năng dự báo. "
      "Dự báo ngoài mẫu (kNN, expanding window, PR-AUC) để dành cho nghiên cứu tiếp nối. Chương 2 tổng quan tài liệu; chương 3 dữ liệu và "
      "phương pháp; chương 4 thiết kế trực quan; chương 5 kết quả khám phá; chương 6 đánh giá bằng mini user study; chương 7 thảo luận giới hạn; "
      "chương 8 kết luận.")

    # ------------------------------------------------------------------ chương 2
    H1("Chương 2. Tổng quan nghiên cứu")
    todo(doc, "chương này viết từ hiểu biết chung về từng bài, chưa đối chiếu với bản gốc. Hãy đọc lại từng bài và sửa cho đúng nội dung "
              "trước khi nộp (đặc biệt Ostrensky & Frota 2023, cần xác nhận tên tác giả).")
    H2("2.1. Hệ thống cảnh báo sớm khủng hoảng tiền tệ")
    P("Hướng \"tín hiệu\" của Kaminsky, Lizondo và Reinhart (1998) theo dõi một nhóm chỉ báo và phát tín hiệu khi chỉ báo vượt ngưỡng trước "
      "khủng hoảng. Eichengreen, Rose và Wyplosz (1996) đưa ra chỉ số áp lực thị trường ngoại hối kết hợp biến động tỷ giá và dự trữ, là cơ sở "
      "của nhãn EMP trong đồ án. Bussière và Fratzscher (2006) tách riêng giai đoạn trước khủng hoảng khỏi giai đoạn hậu khủng hoảng để tránh "
      "lẫn hai trạng thái; đồ án cũng không coi tháng khủng hoảng và 6 tháng sau là \"bình thường\". Boonman và cộng sự (2019) nhấn mạnh việc "
      "dùng dữ liệu thời gian thực thay vì dữ liệu đã hiệu chỉnh, gần với nguyên tắc biến năm chỉ xuất hiện từ tháng công bố ở đây.")
    H2("2.2. Bản đồ trạng thái và phân cụm khủng hoảng")
    P("Sarlin và Peltonen (2013) dùng bản đồ tự tổ chức (SOM) để vẽ trạng thái ổn định tài chính của nhiều nước theo thời gian và theo dõi quỹ "
      "đạo giữa các trạng thái. Araújo và Louçã (2007) nghiên cứu hình học của các cuộc sụp đổ thị trường chứng khoán trong không gian trạng thái; "
      "Göbel và Araújo (2020) phân cụm các chỉ báo khủng hoảng kinh tế từ dữ liệu. Đồ án đi theo ý tưởng bản đồ và quỹ đạo, nhưng dùng PCA theo "
      "tháng và đo \"vùng nguy hiểm\" bằng Neighborhood Lift tính trên không gian gốc, vì bản chiếu 2D làm méo khoảng cách.")
    H2("2.3. Chu kỳ tài chính toàn cầu và rủi ro địa chính trị")
    P("Rey (2015) lập luận rằng chu kỳ tài chính toàn cầu chi phối dòng vốn và giá tài sản bất kể chế độ tỷ giá, là lý do để tách ngoại lực khỏi "
      "chỉ báo nội tại. Chỉ số rủi ro địa chính trị của Caldara và Iacoviello (2022) cung cấp chuỗi GPR riêng từng nước, dùng trực tiếp làm một kênh ngoại lực.")
    H2("2.4. Định vị đồ án")
    mk.table(doc, ["Khía cạnh", "Nghiên cứu đã có", "CRISIS ATLAS bổ sung"], [
        ["Ngoại lực", "Gộp chung với chỉ báo nội tại", "Tách theo kênh truyền dẫn"],
        ["Bản đồ và quỹ đạo", "SOM theo quý, 1990–2011", "PCA theo tháng + Neighborhood Lift"],
        ["Đối tượng tương tự", "Ô trên lưới SOM / cụm quốc gia", "Giai đoạn lịch sử cụ thể, gọi tên được"],
        ["Kiểm chứng với con người", "Không có", "Blind Replay không rò rỉ + mini user study"],
    ], [4, 5.5, 6.5])
    mk.caption(doc, "Bảng 2.4. Định vị đồ án so với nghiên cứu đã có")

    # ------------------------------------------------------------------ chương 3
    H1("Chương 3. Dữ liệu và phương pháp")
    H2("3.1. Phạm vi quốc gia và thời gian")
    P(f"Quốc gia: {', '.join(mk.COUNTRIES)} (12 nước). Giai đoạn {per['start']} đến {per['end']}, theo tháng. Chuẩn hóa, ngưỡng EMP và PCA của "
      f"Blind Replay chỉ dùng dữ liệu đến {per['calibration_end']} rồi đóng băng; Blind Replay chỉ phát lại từ {per['replay_start']}. "
      "Việt Nam chỉ là ca minh họa (illustrative_cases trong config), không vào phân tích chính.")
    P("Ba chỗ dùng nguồn thay thế, đã ghi trong config/sources.yaml: nợ ngắn hạn của Hàn Quốc, Malaysia, Chile lấy từ yêu cầu của ngân hàng "
      "báo cáo BIS vì WDI không có; lạm phát Argentina dùng chỉ số giảm phát GDP vì không có CPI trước 2017; tín dụng tư nhân dùng chuỗi "
      "FD.AST.PRVT.GD.ZS vì đầy đủ cho cả 12 nước.")
    H2("3.2. Biến và nguồn dữ liệu")
    P("Danh mục đầy đủ, kèm kiểu dữ liệu, tần suất và đơn vị, ở Bảng 3.7 (mục 3.7).")
    H2("3.3. Ma trận kênh truyền dẫn")
    ch = cfg["transmission_channels"]
    force_vi = {"d_fed_funds": "Δ lãi suất Fed", "dlog_usd_neer": "Δlog sức mạnh USD", "vix": "VIX", "dlog_brent": "Δlog giá dầu",
                "gpr_country": "Rủi ro địa chính trị (GPR riêng từng nước)"}
    expo_vi = {"st_ext_debt_to_reserves": "Nợ nước ngoài ngắn hạn / dự trữ", "chinn_ito_kaopen": "Mở cửa tài khoản vốn Chinn–Ito (ka_open, 0–1)",
               "net_fuel_imports_signed": "Nhập khẩu ròng nhiên liệu / GDP (có dấu)", None: "Không nhân"}
    mk.table(doc, ["Lực toàn cầu", "Nhân với", "Cơ chế"],
             [[force_vi[v["force"]], expo_vi[v["exposure"]], v["mechanism"]] for v in ch.values()], [4, 5, 7])
    mk.caption(doc, "Bảng 3.3. Ma trận kênh truyền dẫn (nguồn: config/settings.yaml)")
    mk.formula(doc, mk.FORMULAS[0])
    P("Mỗi lực toàn cầu chỉ nhân với đúng một biến phơi nhiễm, chốt từ đầu, để người xem biết ô màu nào đến từ cơ chế nào. Đây là chỉ báo "
      "theo giả thuyết về cơ chế, không phải hệ số nhân quả. Kênh VIX dùng chỉ số mở cửa vốn ở dạng 0–1 (ka_open) vì dạng chuẩn hóa có giá trị "
      "âm làm VIX đổi dấu ở các nền kinh tế đóng cửa.")
    H2("3.4. Nhãn: chỉ số áp lực ngoại hối (EMP)")
    mk.formula(doc, mk.FORMULAS[1])
    emp = cfg["labels"]["emp"]
    P(f"Hệ số σ của tỷ giá và dự trữ tính riêng từng nước trên giai đoạn hiệu chỉnh ({per['start']} đến {per['calibration_end']}). Ngưỡng của mỗi nước "
      f"là trung bình cộng {emp['threshold_main']:.0f} lần độ lệch chuẩn của EMP trong giai đoạn đó (một phía). Đợt cách nhau dưới {emp['merge_gap_months']} "
      f"tháng được gộp; tháng khủng hoảng và {emp['post_crisis_exclusion_months']} tháng sau không tính là \"bình thường\"; tháng tiền khủng hoảng là "
      f"{cfg['labels']['pre_crisis_horizon_months']} tháng trước khởi phát. Ngưỡng {emp['threshold_main']:.0f}σ là kịch bản chính; "
      f"{emp['threshold_sensitivity']:.0f}σ chỉ dùng cho độ nhạy và không đổi để có thêm sự kiện. Kết quả: {n3} đợt ở 3σ và {n2} đợt ở 2σ "
      "trong cửa sổ nghiên cứu.")
    ep = R.episodes[R.episodes.onset_month >= per["start"]]
    rows = []
    thr = R.params[R.params.k == emp["threshold_main"]].set_index("country")["threshold"]  # chỉ ngưỡng chính 3σ

    def lv_cur_cell(iso):
        """Khủng hoảng tiền tệ L&V 2018 của nước: năm (3σ / 2σ nếu có đợt EMP gần, 'không' nếu không)."""
        if R.lvc is None:
            return "chờ tải file"
        x = R.lvc[R.lvc.country == iso]
        return "; ".join(f"{r.lv_start} ({'3σ' if r.emp3_near else ('2σ' if r.emp2_near else 'không')})" for r in x.itertuples()) or "—"

    def lv_bank_cell(iso):
        if R.lv is None:
            return "chờ tải file"
        x = R.lv[R.lv.country == iso]
        return "; ".join(f"{r.lv_start} ({'3σ' if r.emp3_near else ('2σ' if r.emp2_near else 'không')})" for r in x.itertuples()) or "—"

    for iso, name in zip(cfg["countries"], mk.COUNTRIES, strict=True):
        e3 = ep[(ep.country == iso) & (ep.threshold == "3σ")].onset_month.tolist()
        e2 = ep[(ep.country == iso) & (ep.threshold == "2σ")]
        rows.append([name, _num(float(thr[iso]), 2), ", ".join(e3) or "—", str(len(e2)), lv_cur_cell(iso), lv_bank_cell(iso)])
    mk.table(doc, ["Nước", "Ngưỡng 3σ", "Khởi phát 3σ", "Số đợt 2σ", "L&V 2018: khủng hoảng tiền tệ", "L&V 2026: khủng hoảng ngân hàng"], rows,
             [2.3, 1.5, 4.3, 1.2, 3.4, 3.3], font_pt=9)
    mk.caption(doc, "Bảng 3.4. Đợt áp lực ngoại hối theo nước và khủng hoảng của Laeven & Valencia, theo năm; trong ngoặc là loại đợt EMP nằm trong ±1 năm, hoặc "
                    "\"không\" (nguồn: reports/emp_episode_list.csv, emp_params.csv, laeven_valencia_currency_check.csv, laeven_valencia_check.csv)")
    P(f"Đối chiếu tạm với 24 sự kiện nổi tiếng viết tay từ trước khi xem kết quả (config/known_episodes.yaml): khớp {R.known3[0]}/{R.known3[1]} "
      f"sự kiện ở 3σ và {R.known2[0]}/{R.known2[1]} ở 2σ.")
    tol = cfg["labels"]["cross_check"]["lv_tolerance_years"]
    if R.lvc is None:
        todo(doc, "đối chiếu với Laeven & Valencia (cần tải file tay, xem dolater.md), rồi điền Bảng 3.4 và 1–2 câu nhận xét ca khớp, ca không khớp.")
    else:
        last = cfg["labels"]["cross_check"]["lv2018_last_year"]
        n_a, n_a3 = len(R.lvc), int((R.lvc.emp3_near != "").sum())
        n_a23 = int(((R.lvc.emp3_near != "") | (R.lvc.emp2_near != "")).sum())
        n_b, n_b3 = len(R.lvc_emp), int((R.lvc_emp.lv_start_near != "").sum())
        none_at_all = R.lvc[(R.lvc.emp3_near == "") & (R.lvc.emp2_near == "")]
        none_txt = ", ".join(f"{r.country} {r.lv_start}" for r in none_at_all.itertuples()) or "không có"
        no_cur = [k for k in cfg["countries"] if k not in set(R.lvc.country)]
        no_cur_names = [mk.COUNTRIES[list(cfg["countries"]).index(k)] for k in no_cur]
        unmatched = R.lvc_emp[R.lvc_emp.lv_start_near == ""]
        in_no_cur = int(unmatched.country.isin(no_cur).sum())
        oct08 = int((unmatched.onset_month == "2008-10").sum())
        overlap = int(((unmatched.onset_month == "2008-10") & unmatched.country.isin(no_cur)).sum())  # đợt đã tính ở nhóm nước không có khủng hoảng L&V
        after = int(((R.episodes.threshold == "3σ") & (R.episodes.onset_month.str[:4].astype(int) > last)).sum())
        P(f"**Đối chiếu với Laeven và Valencia 2018 (khủng hoảng tiền tệ).** Bản 2018 (WP/18/206) có cột khủng hoảng tiền tệ theo năm, 1970–{last}: đây là "
          f"đối chiếu đúng loại với nhãn EMP, nhưng vẫn chỉ là mô tả vì hai bên khác định nghĩa (L&V theo mức mất giá trong năm, EMP theo tháng, ngưỡng riêng "
          f"từng nước, có cả dự trữ) và L&V chỉ ghi năm. Quy tắc ghép đặt trong config trước khi ghép: khởi phát EMP trùng khi nằm trong ±{tol} năm quanh năm L&V "
          f"(cửa sổ {2 * tol + 1} năm, nên một phần trùng hợp là ngẫu nhiên). Kết quả trong {per['start'][:4]}–{last}: {n_a3}/{n_a} khủng hoảng tiền tệ của "
          f"12 nước có đợt EMP 3σ gần, {n_a23}/{n_a} nếu tính cả 2σ; {none_txt} không có đợt EMP nào ở cả hai ngưỡng (chưa tìm hiểu nguyên nhân, "
          f"xem mục 7.2). Ngược lại chỉ {n_b3}/{n_b} đợt EMP 3σ trong cùng giai đoạn có khủng hoảng tiền tệ L&V gần; {in_no_cur} trong {n_b - n_b3} đợt không "
          f"khớp thuộc {', '.join(no_cur_names) or 'không nước nào'}, nước L&V không ghi khủng hoảng tiền tệ nào, và {oct08} đợt là khởi phát tháng 10/2008 "
          f"(trong đó {overlap} đợt đã tính ở nhóm trước). "
          f"{after} đợt 3σ sau {last} không so được vì file hết ở {last}.")
        P("Để tìm vì sao hai danh sách lệch nhau, trang \"Đối chiếu nhãn\" của app đặt mỗi sự kiện lên hai trục: tỷ giá tăng nhiều nhất trong 12 tháng "
          "và EMP cao nhất so với ngưỡng 3σ (Hình 3.10), kèm hình chi tiết từng nước tách EMP thành phần do tỷ giá và phần do dự trữ. Biểu đồ cho thấy bốn "
          "kiểu lệch, đều do định nghĩa chứ không phải do nhãn bị tính sai: mất giá dàn trải trong năm không có tháng nào vượt ngưỡng (Brazil, Nam Phi 2015); "
          "ngưỡng riêng nhỏ ở nước ít biến động nên dao động vừa đã vượt (Ấn Độ, Chile); đợt do dự trữ giảm chứ không do tỷ giá; và các đợt tỷ giá tăng mạnh "
          "mà L&V tính theo năm không ghi (nhóm 10/2008). Đợt do dự trữ rõ nhất, Chile 8/2007, đã được kiểm trên chuỗi thô: dự trữ giảm 15% trong một tháng "
          "có sẵn trong số liệu IMF (không phải lỗi xử lý), nằm giữa một chuỗi tăng giảm xen kẽ từ ±10% trong khi tỷ giá gần như đứng yên, nên nhiều khả "
          "năng là biến động dự trữ không do thị trường; nguyên nhân cụ thể chưa xác minh. Chi tiết: docs/case_doi_chieu_nhan_LV.md. Nhãn chính không đổi.")
        mk.picture(doc, "case_lv_overview_light.jpg", "Hình 3.10. Mỗi sự kiện một điểm: tỷ giá tăng nhiều nhất trong 12 tháng và EMP cao nhất so với "
                   "ngưỡng 3σ (nguồn: data/processed, reports/laeven_valencia_currency_check*.csv)", width_cm=14)
    if R.lv is not None:
        n_a, n_a3 = len(R.lv), int((R.lv.emp3_near != "").sum())
        n_b, n_b3 = len(R.lv_emp), int((R.lv_emp.lv_start_near != "").sum())
        P(f"Bản 2026 của Laeven và Valencia chỉ có khủng hoảng **ngân hàng** theo năm, nên không kiểm chứng nhãn; nó cho biết các đợt áp lực ngoại hối có đi "
          f"cùng khủng hoảng ngân hàng hay không (cùng quy tắc ±{tol} năm): {n_a3}/{n_a} khủng hoảng ngân hàng có đợt EMP 3σ gần, và {n_b3}/{n_b} đợt EMP 3σ có "
          "khủng hoảng ngân hàng đi kèm. Con số thứ hai thấp là hợp lý vì khủng hoảng ngân hàng hiếm hơn nhiều so với đợt áp lực ngoại hối.")
    H2("3.5. Bốn nguyên tắc chống rò rỉ")
    lags = cfg["anti_leakage"]["annual_publication_lag_months"]
    mk.bullets(doc, [
        "Không dùng thông tin trong cửa sổ tương lai dùng để tính nhãn.",
        f"Biến năm chỉ xuất hiện từ tháng được công bố (độ trễ: WDI {lags['wdi']} tháng, tổ hợp BIS {lags['bis_composite']} tháng, Chinn–Ito "
        f"{lags['chinn_ito']} tháng; chỉ điền xuôi, không nội suy ngược). Blind Replay vì vậy là \"phát lại giả thời gian thực\" (pseudo-real-time), "
        "vì không có dữ liệu theo phiên bản công bố.",
        f"Chuẩn hóa và PCA của Blind Replay fit đến hết {per['calibration_end'][:4]} rồi đóng băng.",
        "Tháng khủng hoảng và 6 tháng sau không tính là \"bình thường\".",
    ], numbered=True)
    H2("3.6. Không gian trạng thái, PCA và Neighborhood Lift")
    lf, ft = cfg["lift"], cfg["features"]
    P("Ba không gian đặc trưng được so trong ablation: **B** nội tại (dễ tổn thương V và chống chịu R), **C** ngoại lực hiệu dụng (năm kênh của "
      "Bảng 3.3), **D** = C + B. Không gian G (bốn lực toàn cầu thô, giống nhau ở mọi nước trong cùng tháng) chỉ báo cáo riêng. Mỗi nhóm có trọng "
      f"số bằng nhau; chuẩn hóa chung cho mọi nước (có bản chuẩn hóa từng nước để so), cắt ở ±{ft['zscore_clip']:.0f} sau z-score, "
      "biến lạm phát và GPR qua asinh để nén đuôi dày.")
    mk.formula(doc, mk.FORMULAS[2])
    P(f"Neighborhood Lift L của một điểm là tỷ lệ các láng giềng (k gần nhất) có khủng hoảng trong h = {cfg['labels']['pre_crisis_horizon_months']} "
      "tháng tới, chia cho tỷ lệ nền π. Láng giềng tính trên **không gian gốc**, không trên bản chiếu 2D. Loại láng giềng cùng nước trong "
      f"±{lf['exclude_same_country_months']} tháng và cùng làn sóng; làn sóng của một dòng là làn sóng của đợt khởi phát kế tiếp (quy tắc chính), "
      "còn làn sóng theo lịch là độ nhạy. Ở Blind Replay dòng truy vấn chỉ được dùng làn sóng theo lịch (khởi phát kế tiếp của nó là tương lai) và "
      "láng giềng phải có kết quả đã quan sát được (tháng j + 12 ≤ tháng đang xem). Giá trị k = "
      f"{', '.join(str(k) for k in lf['k_values'])}, mặc định {lf['k_default']}; không hiển thị Lift khi ít hơn {lf['min_neighbors']} láng giềng có nhãn.")
    P(f"PC1 và PC2 giữ {_num(R.pc12, 1)}% phương sai và độ tin cậy của bản chiếu là {_num(R.trust)} (trustworthiness, 20 láng giềng; 1 là hoàn hảo): "
      "bản đồ 2D chỉ là cái nhìn một phần, và con số này luôn hiển thị dưới bản đồ.")
    mk._v2_data(doc, H2)

    # ------------------------------------------------------------------ chương 4
    H1("Chương 4. Thiết kế trực quan")
    H2("4.1. Trừu tượng hóa dữ liệu và nhiệm vụ (khung Munzner)")
    mk.table(doc, ["Dữ liệu", "Nhiệm vụ", "Kênh thị giác"], [
        ["Bảng đa biến quốc gia × tháng (12 × 360); chuỗi thời gian; sự kiện khởi phát",
         "Khám phá: ngoại lực tích tụ khi nào, nước nào phơi nhiễm nhiều",
         "Màu phân kỳ trên heatmap; vị trí trên trục chung"],
        ["Điểm trong không gian 2D theo pha, quỹ đạo của một nước",
         "So sánh trạng thái hiện tại với lịch sử", "Vị trí, màu và hình dạng marker theo pha; đuôi mờ của quỹ đạo"],
        ["Các làn sóng quanh tháng khởi phát (−24 đến +12 tháng)",
         "So sánh hình dạng giữa các làn sóng", "Small multiples cùng thang đo"],
        ["Một tháng trong quá khứ với dữ liệu bị che", "Phán đoán rồi đối chiếu kết quả", "Thanh trượt thời gian, nút mở kết quả"],
    ], [5.5, 5, 5.5], font_pt=10)
    mk.caption(doc, "Bảng 4.1. Dữ liệu, nhiệm vụ và kênh thị giác")
    H2("4.2. Năm module liên kết")
    modules = [
        ("Module 1 · Global Force Spectrum", "Ngoại lực tích tụ khi nào?",
         "Heatmap 5 lực × 360 tháng, màu phân kỳ theo z-score; Fed, USD, dầu hiển thị thay đổi 12 tháng để thấy khối tích tụ, ma trận kênh vẫn dùng thay đổi theo tháng.",
         "item1_m1_light.jpg"),
        ("Module 2 · Exposure Matrix", "Ai hứng đòn nặng nhất, qua kênh nào?",
         "Heatmap 12 nước × tháng của ngoại lực hiệu dụng, một tab mỗi kênh, chấm trắng ở tháng khởi phát; bản đồ thế giới chạy ngoại tuyến bên dưới, bấm nước để chọn.",
         "item6_map_2008-10_light.jpg"),
        ("Module 3 · Economic State Space", "Trạng thái tiền khủng hoảng có tụ lại không?",
         "PCA 2D, ba lớp (pha, mật độ, Lift), mũi tên loading, quỹ đạo có đuôi mờ; dưới bản đồ có phương sai giữ lại, độ tin cậy và đường Lift kèm dải theo k.",
         "item1_m3_light.jpg"),
        ("Module 4 · Crisis Fingerprint", "Các làn sóng giống hay khác nhau?",
         "Small multiples từ −24 đến +12 tháng quanh khởi phát, cùng thang đo, nhãn trực tiếp ở đầu cuối đường.", "item1_m4_light.jpg"),
        ("Module 5 · Blind Replay", "Nếu đứng ở quá khứ, ta có nhận ra không?",
         "Thanh trượt từ 2006, che tương lai; người xem đánh dấu rồi bấm mở; 5 giai đoạn tương tự đã biết kết cục.", "item2_m5_labels_light.jpg"),
    ]
    for k, (name, q, enc, img) in enumerate(modules, start=1):
        doc.add_paragraph(name, style="Heading 3")
        P(f"**Câu hỏi:** {q}")
        P(f"**Encoding:** {enc}")
        mk.picture(doc, img, f"Hình 4.{k}. {name}", width_cm=14)
    H2("4.3. Liên kết giữa các module và hai chế độ")
    P("Khoảng thời gian chọn (hai thanh trượt hoặc kéo hộp trên biểu đồ) và quốc gia đang chọn dùng chung cho các trang; bấm một nước ở bản đồ "
      "hay bấm một điểm ở bản đồ trạng thái đổi nước đang chọn và làm sáng hàng của nước đó ở Module 2. **Historical Atlas** fit chuẩn hóa và PCA "
      f"trên toàn lịch sử, dùng để phân tích hồi cứu; **Blind Replay** fit đến {per['calibration_end']} rồi đóng băng và chỉ dùng thông tin có "
      "sẵn tại tháng đang xem.")
    H2("4.4. Màu sắc")
    P("Xem mục 4.8 (màu HSL, in trắng đen, người mù màu).")
    H2("4.5. Before / after")
    P("Xem mục 4.9: bảng quyết định thiết kế và các cặp trước/sau, gồm cặp 12 đường tỷ giá chồng nhau với Exposure Matrix.")
    mk._v2_design(doc, H2)

    # ------------------------------------------------------------------ chương 5
    H1("Chương 5. Kết quả khám phá")
    H2("5.1. Ngoại lực tích tụ trước các làn sóng (Q1)")
    P("Ở Module 1, thay đổi 12 tháng làm các đợt Fed thắt chặt 2004–06, 2017–18 và 2022 hiện thành khối liền thay vì mã vạch của thay đổi theo "
      "tháng. Lưu ý: chuỗi lãi suất Fed gần như phẳng trong năm 2013 (thay đổi theo tháng trong ±0,04 điểm), nên \"Fed thắt chặt 2013\" không hiện "
      "ra ở lực này; cú sốc lãi suất 2013 (taper tantrum) nằm ở lợi suất dài hạn, không thuộc định nghĩa lực hiện tại.")
    mk.picture(doc, "item1_m1_light.jpg", "Hình 5.1. Module 1: năm lực toàn cầu theo tháng, thay đổi 12 tháng", width_cm=14)
    H2("5.2. Ai hứng đòn, qua kênh nào (Q1)")
    P("Ở Module 2, cùng một cú sốc toàn cầu tô màu khác nhau theo hàng vì phơi nhiễm khác nhau. Tháng 10/2008 bản đồ đánh dấu đúng 6 nước có "
      "khởi phát trong tháng, và kênh VIX tô đậm các nước mở cửa vốn nhiều hơn. Kênh giá dầu cho hai nhóm ngược màu nhau: nước nhập khẩu ròng "
      "nhiên liệu và nước xuất khẩu nhận dấu trái nhau.")
    mk.picture(doc, "item6_map_2008-10_light.jpg", "Hình 5.2. Bản đồ tháng 10/2008: viền đỏ sẫm là nước khởi phát trong tháng", width_cm=14)
    H2("5.3. Vùng tiền khủng hoảng trên bản đồ trạng thái (Q2)")
    d_h, d_b = R.row("D", "historical"), R.row("D", "blind")
    P(f"Bản chiếu 2D giữ {_num(R.pc12, 1)}% phương sai nên chỉ là cái nhìn một phần (độ tin cậy {_num(R.trust)}). Tháng tiền khủng hoảng chồng "
      "lên tháng bình thường; tháng khủng hoảng và hậu khủng hoảng nằm về phía rìa. Với không gian D, AUC mô tả của Lift là "
      f"{_num(float(d_h.auc))} (historical) và {_num(float(d_b.auc))} (blind): chỉ hơi trên 0,5 (0,5 là không phân biệt được gì), nên không có vùng tiền khủng hoảng tách bạch. "
      "Đã thử thêm các thành phần cao hơn và Lift trên không gian gốc: không thêm được nhiều. Đây là phát hiện của đồ án, không phải thất bại "
      "cần che: bản đồ giúp xem quỹ đạo và giai đoạn tương tự, không giúp \"khoanh vùng nguy hiểm\".")
    mk.picture(doc, "item1_m3_light.jpg", "Hình 5.3. Module 3: bản đồ trạng thái theo pha", width_cm=14)
    H2("5.4. Ablation: không gian nào lộ ra cấu trúc khủng hoảng")
    P("Thước đo: Lift tại tháng tiền khủng hoảng trừ Lift tại tháng bình thường, trung bình qua k = 10, 20, 30, 50; ngưỡng 3σ, quy tắc làn sóng "
      "chính. Đây là số mô tả trong mẫu, không phải dự báo. Cột \"khoảng\" là khoảng giá trị qua các k, chưa phải khoảng tin cậy.")
    rows = []
    for mode in ("historical", "blind"):
        for sp, desc in (("B", "Nội tại (V, R)"), ("C", "Ngoại lực hiệu dụng"), ("D", "C + B"), ("G", "Lực toàn cầu thô (riêng)")):
            r = R.row(sp, mode)
            rows.append([mode, sp, desc, f"{_num(float(r.lift_pre))} ({_num(float(r.lift_pre_min))}–{_num(float(r.lift_pre_max))})",
                         _num(float(r.lift_normal)), _num(float(r["diff"]), 2, True), _num(float(r.auc)), f"{int(r.n_pre)} / {int(r.n_normal)}"])
    mk.table(doc, ["Chế độ", "Không gian", "Đặc trưng", "Lift tháng pre (khoảng qua k)", "Lift tháng normal", "Hiệu", "AUC mô tả", "n pre / normal"],
             rows, [1.9, 1.5, 3.2, 3.2, 1.7, 1.4, 1.5, 1.6], font_pt=9)
    mk.caption(doc, "Bảng 5.4a. Kết quả ablation, 3σ, quy tắc onset (nguồn: reports/ablation_summary.csv)")
    pairs = []
    for mode in ("historical", "blind"):
        for pair in ("C − B", "D − B", "D − C"):
            pairs.append([mode, pair, R.ci_text(mode, "ep_cluster", pair), R.ci_text(mode, "wave_cluster", pair)])
    mk.table(doc, ["Chế độ", "Cặp", "Theo cụm đợt: hiệu [khoảng bootstrap 95%]", "Theo cụm làn sóng: hiệu [khoảng bootstrap 95%]"],
             pairs, [2.2, 1.8, 6, 6], font_pt=9)
    mk.caption(doc, "Bảng 5.4b. Chênh lệch giữa các không gian, bootstrap theo cụm (nguồn: reports/ablation_bootstrap.csv)")
    lo_cb_e, lo_cb_w = R.ci("historical", "ep_cluster", "C − B")[1], R.ci("historical", "wave_cluster", "C − B")[1]
    lo_db_e, lo_db_w = R.ci("historical", "ep_cluster", "D − B")[1], R.ci("historical", "wave_cluster", "D − B")[1]
    P(f"Cách đọc. Ở chế độ historical, **C − B = {_num(h_cb, 2, True)}** với cận dưới bootstrap lần lượt là "
      f"{_num(lo_cb_e, 2, True)} theo cụm đợt và {_num(lo_cb_w, 2, True)} theo cụm làn sóng. "
      f"D − B cũng dương ({_num(h_db, 2, True)}) với cận dưới {_num(lo_db_e, 4, True)} và {_num(lo_db_w, 4, True)}. "
      "Cận theo cụm làn sóng rất sát 0. "
      f"**Hiệu Lift của D chỉ {_num(R.diff('D', 'historical'), 2, True)}**. Chênh lệch D − B chủ yếu đến từ hiệu âm của B "
      f"({_num(R.diff('B', 'historical'), 2, True)}). Hai khoảng của D − C đều chứa 0. Ở chế độ blind, mọi khoảng trong bảng đều chứa 0.")
    ww = R.by_wave[(R.by_wave["mode"] == "historical") & (R.by_wave.label == "3s") & (~R.by_wave.strict) & (R.by_wave.rule == "onset")]
    wave_order = [w for w in ww.wave.unique() if w != "none"] + (["none"] if "none" in set(ww.wave) else [])
    rows = []
    for sp in ("B", "C", "D", "G"):
        x = ww[ww.space == sp].set_index("wave")
        rows.append([sp] + [_num(float(x.loc[w, "lift_pre"])) if w in x.index else "—" for w in wave_order])
    npre = ww[ww.space == "D"].set_index("wave")["n_pre"]
    rows.append(["n tháng pre"] + [str(int(npre.get(w, 0))) for w in wave_order])
    mk.table(doc, ["Không gian"] + [("ngoài làn sóng" if w == "none" else str(w)) for w in wave_order], rows, font_pt=9)
    mk.caption(doc, "Bảng 5.4c. Lift tại tháng tiền khủng hoảng theo làn sóng, historical (nguồn: reports/ablation_by_wave.csv)")
    P("Lift theo từng làn sóng dao động mạnh (số tháng pre ở mỗi làn sóng không bằng nhau, và 2013, 2018, 2020, 2022 chỉ có 1–2 đợt), nên một "
      "con số trung bình không nên được đọc như một quy luật chung cho mọi làn sóng.")
    mk.picture(doc, "item5_forest_dark.jpg", "Hình 5.4. Forest plot các cặp C − B, D − B, D − C (nguồn: reports/ablation_bootstrap.csv)", width_cm=14)
    H2("5.5. Dấu vân tay các làn sóng (Q2)")
    cnt = R.episodes[(R.episodes.threshold == "3σ") & (R.episodes.onset_month >= per["start"])].wave.astype(str).value_counts()
    P("Số đợt 3σ theo làn sóng: " + ", ".join(f"{w}: {int(cnt[w])}" for w in ("1997", "2008", "2013", "2018", "2020", "2022") if w in cnt)
      + f"; ngoài mọi làn sóng đã định nghĩa: {int(cnt.get('none', 0))} trên {n3}. Ở Module 4 các ô 2013, 2018, 2020 và 2022 chỉ có 1–2 đợt nên "
      "đường trung bình trong ô là số liệu của một hai trường hợp, và giao diện cảnh báo điều đó. Giả thuyết ban đầu \"1997 tích tụ chậm, "
      "2020 đổ ập\" **không** hiện rõ trong áp lực của ngoại lực hiệu dụng; đồ án không khẳng định nó.")
    mk.picture(doc, "item1_m4_light.jpg", "Hình 5.5. Module 4: các làn sóng quanh tháng khởi phát", width_cm=14)
    H2("5.6. Phân tích độ nhạy")
    rows = []
    for label, kw in (("Chính: 3σ, quy tắc onset", {}), ("Quy tắc làn sóng theo lịch (calendar)", {"rule": "calendar"}),
                      ("Biến thể nghiêm: loại mọi nước trong ±6 tháng", {"strict": True}), ("Ngưỡng 2σ", {"label": "2s"})):
        for mode in ("historical", "blind"):
            if kw.get("strict") and mode == "blind":
                continue  # ở blind biến thể nghiêm trùng bản thường (láng giềng đã phải cách ít nhất 12 tháng)
            rows.append([label, mode] + [_num(R.diff(sp, mode, **kw), 2, True) for sp in ("B", "C", "D")])
    for mode in ("historical", "blind"):
        rows.append(["Bỏ tỷ giá và dự trữ theo tháng khỏi R (B_nofx, D_nofx)", mode, _num(R.diff("B_nofx", mode), 2, True), "—",
                     _num(R.diff("D_nofx", mode), 2, True)])
    mk.table(doc, ["Biến thể", "Chế độ", "B", "C", "D"], rows, [7, 2.4, 2, 2, 2], font_pt=9)
    mk.caption(doc, "Bảng 5.6. Hiệu Lift pre − normal trong các biến thể (nguồn: reports/ablation_summary.csv)")
    P("Ở chế độ blind, biến thể nghiêm trùng bản thường nên không có dòng riêng. Kết luận về độ nhạy: ở historical C tách tốt hơn B và D − B dương "
      f"trong mọi biến thể, nhưng độ lớn thay đổi nhiều (ở 3σ, hiệu của B từ {_num(R.diff('B', 'historical', rule='calendar'), 2, True)} đến "
      f"{_num(R.diff('B', 'historical', strict=True), 2, True)} tùy biến thể). D tự nó gần 0 hoặc âm khi dùng biến thể nghiêm "
      f"({_num(R.diff('D', 'historical', strict=True), 2, True)}) hoặc khi bỏ tỷ giá và dự trữ ({_num(R.diff('D_nofx', 'historical'), 2, True)}), "
      "nên D − B dương chủ yếu do B âm chứ không phải D tách tốt.")
    mk._v2_results(doc, H2)

    # ------------------------------------------------------------------ chương 6
    H1("Chương 6. Đánh giá: mini user study (Q3)")
    H2("6.0. Thiết kế")
    P("Thiết kế within-subjects: mỗi người dùng cả hai giao diện, đảo thứ tự giao diện và bộ nhiệm vụ theo sơ đồ 2 × 2 (8 người, mỗi ô 2 người), "
      "để hiệu ứng học và độ khó của bộ nhiệm vụ không lẫn vào kết quả. Cả hai giao diện dùng cùng biến, cùng giai đoạn, cùng quy tắc che tương "
      "lai; chỉ khác cách trình bày. Có hai loại nhiệm vụ: **US2** (phán đoán kiểu Blind Replay: \"nước này có bị áp lực ngoại hối trong 12 tháng "
      "tới không?\", tên nước và năm được ẩn, có cả ca thật lẫn báo động giả, loại các làn sóng 2008 và 2020 và các cuộc khủng hoảng nổi tiếng) "
      "và **US1** (\"trong tháng X, theo kênh Y, 3 nước nào chịu ngoại lực hiệu dụng lớn nhất?\"). Đo độ chính xác (so với nhãn EMP hoặc đáp án "
      "tính từ Module 2), thời gian, độ tự tin 1–5 và hai câu hỏi mở. Với 8 người chỉ báo cáo mô tả, không tuyên bố ý nghĩa thống kê.")
    design = cfg["user_study"]["design"]
    mk.table(doc, ["Người", "Phần 1 (giao diện, bộ)", "Phần 2 (giao diện, bộ)"],
             [[p, f"{a[0][0]} · {a[0][1]}", f"{a[1][0]} · {a[1][1]}"] for p, a in design.items()], [3, 6.5, 6.5], font_pt=10)
    mk.caption(doc, "Bảng 6.0. Sơ đồ 2 × 2 (A = CRISIS ATLAS, B = baseline chuỗi thời gian; nguồn: config/settings.yaml)")
    H2("6.0b. Kết quả")
    todo(doc, "điền kết quả sau khi chạy user study: bảng dưới (độ chính xác US2, số nước đúng US1, thời gian trung vị, độ tự tin, báo động giả), "
              "dot plot, trích ý kiến mở. Trang \"Đáp ứng User Stories\" của app tự tính bảng mô tả từ user_study/responses/*.csv.")
    mk.table(doc, ["Chỉ số", "CRISIS ATLAS", "Dashboard chuỗi thời gian"], [
        ["Độ chính xác US2 (TB, /4)", "", ""], ["Số nước đúng US1 (TB, /3)", "", ""],
        ["Thời gian trả lời (giây, trung vị)", "", ""], ["Độ tự tin (1–5, TB)", "", ""], ["Báo động giả", "", ""],
    ], [6.5, 4.5, 5])
    mk.caption(doc, "Bảng 6.0b. Kết quả mini user study (mô tả)")
    mk._v2_eval(doc, H2)

    # ------------------------------------------------------------------ chương 7
    H1("Chương 7. Thảo luận và giới hạn")
    H2("7.1. Kiểm soát sai lệch")
    mk.table(doc, ["Bẫy", "Xử lý"], [
        ["Blind Replay ngầm chứa tương lai", "Fit đến 2005 rồi đóng băng; che nhãn, sự kiện, láng giềng chưa đủ thời gian quan sát"],
        ["Thiên kiến nhìn lại", "Vẽ cả báo động giả; Blind Replay"],
        ["Các nước cùng tháng dính nhau", "Loại láng giềng cùng nước ±12 tháng và cùng làn sóng (quy tắc onset chính, calendar là độ nhạy)"],
        ["Nhãn và đặc trưng trùng nhau", "Bỏ tỷ giá và dự trữ theo tháng để kiểm tra độ nhạy (Bảng 5.6)"],
        ["Đổi ngưỡng để đủ sự kiện", "3σ chính, 2σ chỉ để độ nhạy, định nghĩa từ đầu"],
        ["\"Đông điểm\" bị hiểu là \"nguy hiểm\"", "Neighborhood Lift so với tỷ lệ nền, không dùng mật độ thô"],
        ["PCA bóp méo khoảng cách", "Báo cáo phương sai giữ lại và độ tin cậy; Lift trên không gian gốc"],
        ["Chuẩn hóa quyết định ai gần ai", "Chuẩn hóa chung + bản chuẩn hóa từng nước để so"],
    ], [6, 10])
    mk.caption(doc, "Bảng 7.1. Các bẫy và cách xử lý")
    H2("7.2. Giới hạn")
    mk.bullets(doc, [
        f"**Ít đợt độc lập, dồn cục theo làn sóng:** {n3} đợt 3σ, trong đó 6 ở 1997 và 7 ở 2008; {int(cnt.get('none', 0))} đợt nằm ngoài mọi làn sóng "
        "đã định nghĩa (danh sách làn sóng trong config có thể cần bổ sung, nhưng sẽ đổi kết quả nên là quyết định riêng).",
        "**Đồng biến động, không nhân quả;** ma trận kênh truyền dẫn là giả thuyết cơ chế.",
        "**Không có dữ liệu theo phiên bản công bố (vintage):** Blind Replay là giả thời gian thực, độ trễ công bố là ước lượng thận trọng.",
        "**Ngưỡng EMP tính riêng từng nước** (ví dụ Ấn Độ thấp, Indonesia cao), nên số đợt khác nhau giữa các nước; chưa chạy ngưỡng gộp làm độ nhạy.",
        "**Đối chiếu nhãn tiền tệ với Laeven và Valencia 2018 chỉ ở mức mô tả:** L&V chỉ có năm và hết ở 2017 (các đợt 2018 trở đi không so được); "
        "một số khủng hoảng L&V (Brazil và Nam Phi 2015) không có đợt EMP ở cả hai ngưỡng, và nhiều đợt EMP 3σ (nhất là Ấn Độ, Chile) không có khủng hoảng L&V "
        "đi kèm. Biểu đồ chẩn đoán (mục 3.4) cho thấy các lệch này đến từ định nghĩa: ngưỡng tính riêng từng nước trên 1995–2005 làm độ nhạy của nhãn khác "
        "nhau giữa các nước, và nhãn theo tháng bỏ sót mất giá dàn trải trong năm.",
        "**Thành phần dự trữ của EMP có thể phản ứng với biến động không do thị trường:** ví dụ Chile 8/2007, dự trữ giảm 15% trong một tháng khi tỷ giá đứng "
        "yên; số liệu đúng như nguồn, nguyên nhân chưa xác minh.",
        "**Tín hiệu yếu:** AUC mô tả của Lift gần 0,5, bản đồ 2D giữ khoảng một phần ba phương sai; kết quả blind không có khoảng bootstrap nào tách khỏi 0.",
        "**Baseline chưa mạnh nhất có thể:** bảng giai đoạn tương tự và Lift của ATLAS dùng lịch sử của các nước khác, còn baseline chỉ có chuỗi của nước "
        "đang xem cộng chuỗi toàn cầu; đó là một phần của điều được so, nhưng hội đồng có thể coi là chưa công bằng.",
        "**Proxy nợ ngắn hạn yếu ở Argentina, Thái Lan và Nam Phi,** trong khi đây là biến phơi nhiễm của kênh Fed; chưa chạy ablation có và "
        "không có biến này.",
        "**Lực Fed là lãi suất ngắn hạn,** nên không thấy cú sốc taper tantrum 2013 (nằm ở lợi suất dài hạn); chưa thêm lợi suất 10 năm vì sẽ đổi "
        "định nghĩa lực.",
        "**Chưa có nhãn phụ theo mất giá cộng dồn 12 tháng,** nên các đợt mất giá dàn trải trong năm (Brazil và Nam Phi 2015) vẫn không có nhãn.",
        "**Mini user study chỉ 8 người,** mô tả, không kiểm định.",
        "**Các hướng trên được cân nhắc và cố ý để lại** (quyết định ngày 6/12/2026): làm lúc này nghĩa là đổi định nghĩa hoặc kết quả sau khi đã xem "
        "số liệu.",
    ])

    # ------------------------------------------------------------------ chương 8
    H1("Chương 8. Kết luận và hướng phát triển")
    P("**Q1.** Ngoại lực tích tụ thành khối liền ở các đợt Fed thắt chặt 2004–06, 2017–18 và 2022, và cùng một cú sốc tô màu khác nhau theo "
      "nước vì phơi nhiễm khác nhau. Ở mức mô tả trong mẫu, ngoại lực hiệu dụng tách tháng tiền khủng hoảng tốt hơn chỉ báo nội tại khi dùng toàn "
      f"lịch sử (C {MINUS} B {_num(h_cb, 2, True)}), nhưng không còn khác biệt đáng tin ở chế độ blind.")
    P("**Q2.** Tháng tiền khủng hoảng không tụ thành vùng riêng trên bản đồ 2D; các làn sóng chưa đủ đợt để kết luận chúng giống hay khác nhau, "
      "nhất là 2013, 2018, 2020 và 2022.")
    P("**Q3.**")
    todo(doc, "viết câu trả lời Q3 theo kết quả user study (giao diện mới có hơn, bằng, hay kém baseline; vì sao). Kết quả nào cũng là phát hiện hợp lệ.")
    P("Hướng tiếp theo: dự báo ngoài mẫu (kNN, expanding window, PR-AUC) với dữ liệu theo phiên bản công bố, bổ sung các làn sóng còn thiếu sau khi "
      "tìm hiểu các đợt không khớp với Laeven và Valencia 2018, và một baseline mạnh hơn cho phép xem chuỗi của các nước khác (ẩn danh) đến tháng đang khóa.")

    H1("Tài liệu tham khảo")
    for ref in mk.REFERENCES:
        mk.para(doc, ref, style="List Number")

    H1("Phụ lục")
    H2("A. Từ điển dữ liệu")
    P("Bảng 3.7 (mục 3.7) là danh mục biến; chi tiết nguồn và ngày tải nằm ở docs/02_Nhat_ky_du_lieu.docx.")
    todo(doc, "ghi ngày tải và phiên bản các file tải tay (GPR, Chinn–Ito, GeoJSON bản đồ, Laeven & Valencia) vào docs/02_Nhat_ky_du_lieu.docx.")
    H2("B. Tham số cấu hình")
    P("Trích config/settings.yaml (toàn bộ tham số của phân tích nằm ở đó, không viết cứng trong mã):")
    for line in (ROOT / "config" / "settings.yaml").read_text(encoding="utf-8").splitlines():
        p = doc.add_paragraph()
        r = p.add_run(line)
        r.font.name = "Consolas"
        r.font.size = Pt(8)
        p.paragraph_format.space_after = Pt(0)
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    H2("C. Tài liệu user study")
    todo(doc, "đính kèm phiếu đồng ý, phiếu trả lời và bộ ca đã ẩn tên nước/năm (docs/03_User_study.docx, user_study/).")
    doc.save(path)
