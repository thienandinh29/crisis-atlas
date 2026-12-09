"""Báo cáo v3 (docs/01_Bao_cao_do_an_v3.docx) theo khung docs/khung_v3_slide_bao_cao.md: kể theo hai người dùng, chương theo thứ tự rubric.

    uv run python scripts/report_v3.py           # chỉ tạo khi file chưa có
    uv run python scripts/report_v3.py --force   # ghi đè (mất phần đã sửa tay trong v3!)

Không đụng tới docs/01_Bao_cao_do_an_v2.docx hay file Word nào khác. Dùng lại hàm dựng Word của make_docs.py và các con số của
report_v2.py (đọc thẳng từ reports/ và config); các con số mới (kịch bản theo vai) lấy từ crisis_atlas.analysis.role_scenarios,
cùng nguồn với trang 11 của app và đã có test. Chữ đỏ [CẦN ĐIỀN] là chỗ chỉ người làm đồ án điền được.
"""

from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace

import pandas as pd
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "01_Bao_cao_do_an_v3.docx"


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(f"{name}.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def build(path: Path) -> None:
    from crisis_atlas.analysis.role_scenarios import us1_scenario, us2_scenario
    from crisis_atlas.config import PROCESSED_DIR, RAW_DIR
    from crisis_atlas.viz import beforeafter, catalog, data, stories

    md = _load("make_docs")
    v2 = _load("report_v2")
    mk = SimpleNamespace(**vars(md))
    R = v2.Results()
    _num, todo, MINUS = v2._num, v2.todo, v2.MINUS
    cfg, per = R.cfg, R.cfg["period"]
    n3, n2 = R.n_episodes("3σ"), R.n_episodes("2σ")
    h_cb = R.diff("C", "historical") - R.diff("B", "historical")
    h_db = R.diff("D", "historical") - R.diff("B", "historical")
    cnt = R.episodes[(R.episodes.threshold == "3σ") & (R.episodes.onset_month >= per["start"])].wave.astype(str).value_counts()
    now, contrast = cfg["us1_watch"]["scenario_months"]
    s1 = {m: us1_scenario(m) for m in (now, contrast)}
    s2 = {m: us2_scenario(m) for m in (now, contrast)}
    names = data.country_names()
    from crisis_atlas.analysis import study as study_mod

    study_log = study_mod.load_responses()  # user_study/responses/*.csv, ngoài git; None nếu chưa có
    if study_log is not None:
        cases_set = dict(zip(*[pd.read_csv(ROOT / "user_study" / "cases.csv", encoding="utf-8-sig")[c] for c in ("case", "set")], strict=True))
        u1 = study_log[study_log.kind == "US1"]
        u2 = study_log[(study_log.kind != "US1") & (study_log.kind != "trong đợt")].assign(set=lambda d: d.case.map(cases_set))
        us1_s = u1.groupby("interface").score.mean().to_dict()
        us2_s = u2.groupby("interface").correct.mean().astype(float).to_dict()

    def mon(m: str) -> str:
        y, mm = m.split("-")
        return f"{int(mm)}/{y}"

    def nm(codes) -> str:
        return ", ".join(names[c] for c in codes) or "không có"

    # Fed 2017–18 và 2022–23 (cùng cách tính với kịch bản bảo vệ, có test ở tests/test_defense_v2.py)
    ff = pd.read_csv(RAW_DIR / "fed_funds.csv", parse_dates=["date"]).set_index("date")["value"]
    fs = pd.read_csv(PROCESSED_DIR / "force_spectrum.csv", parse_dates=["date"]).set_index("date")
    panel = data.load_panel()
    w18 = panel[(panel.date >= "2017-06") & (panel.date <= "2018-08")].groupby("country").st_ext_debt_to_reserves.mean()
    fed = {"a17": ff["2017-06"].iloc[0], "b18": ff["2018-08"].iloc[0], "a22": ff["2022-03"].iloc[0], "b23": ff["2023-07"].iloc[0],
           "z18": fs.loc["2017-06":"2018-12", "z_fed"].max(), "z22": fs.loc["2022-03":"2023-07", "z_fed"].max()}

    doc = mk.new_doc()
    mk.title_page(doc, "CRISIS ATLAS", mk.SUBTITLE,
                  [mk.COURSE, "Sinh viên thực hiện: ……………………", "Giảng viên hướng dẫn: ……………………",
                   "Link app: ……  ·  Repo: ……  ·  Video demo: ……", "Tháng …/2026"])
    mk.add_toc(doc)
    H1 = lambda t: doc.add_paragraph(t, style="Heading 1")
    H2 = lambda t: doc.add_paragraph(t, style="Heading 2")
    H3 = lambda t: doc.add_paragraph(t, style="Heading 3")
    P = lambda t: mk.para(doc, t)

    mk.note(doc, "Bản nháp v3, theo khung docs/khung_v3_slide_bao_cao.md: kể theo hai người dùng, chương theo thứ tự rubric. Mọi con số "
                 "đọc từ reports/, config và các hàm đã có test lúc dựng file. Chữ đỏ [CẦN ĐIỀN] là chỗ chỉ bạn điền được. Các mục gắn "
                 "\"rubric x.y\" đối chiếu với docs/rubric_mapping.md (bảng ở Phụ lục D). Bạn nên đọc và viết lại bằng giọng của mình.")

    # ================================================================== tóm tắt
    H1("Tóm tắt")
    P("CRISIS ATLAS là hệ thống trực quan tương tác gồm năm module liên kết, mô tả 12 nền kinh tế mới nổi "
      f"({', '.join(mk.COUNTRIES)}) từ 1995 đến 2024 (360 tháng): các nền kinh tế đã ở đâu trước các đợt áp lực ngoại hối, và ngoại lực toàn "
      "cầu (lãi suất Fed, đồng USD, VIX, giá dầu, rủi ro địa chính trị) đè lên nước nào, qua kênh nào. Đồ án phục vụ hai người dùng: "
      "**giám đốc rủi ro** của một quỹ (US1) cần biết lực nào đang tích tụ và nước nào hứng nặng nhất, để giảm tỷ trọng trước khi áp lực bùng "
      "phát; **chuyên viên phân tích** (US2) xem từng nước so với các giai đoạn lịch sử tương tự để viết báo cáo cảnh báo có căn cứ. "
      f"Nhãn là chỉ số áp lực ngoại hối (EMP) vượt ngưỡng 3σ của từng nước ({n3} đợt khởi phát). Ở chế độ Blind Replay, chuẩn hóa và PCA "
      f"đóng băng đến {per['calibration_end']} và mọi module dừng ở tháng đang xem, nên cả hai người dùng chỉ thấy những gì đã biết lúc ra quyết định.")
    P(f"Chạy thật ở {mon(now)}: danh sách theo dõi của US1 gồm {nm(s1[now]['listed'])}; ba nước bị áp lực sau đó đều nằm trong danh sách. "
      f"US2 cảnh báo {nm(s2[now]['hit'])} (đúng) nhưng không đủ căn cứ để cảnh báo {nm(s2[now]['missed'])}, cũng khởi phát 3σ tháng 8/2018. "
      f"Ở {mon(contrast)}, danh sách bỏ sót {nm([c for c, _ in s1[contrast]['missed3']])}. Trên toàn mẫu, căn cứ yếu: ngoại lực hiệu dụng tách tháng "
      f"tiền khủng hoảng tốt hơn chỉ báo nội tại khi dùng toàn lịch sử (C {MINUS} B {_num(h_cb, 2, True)}), còn ở chế độ blind mọi khoảng "
      "bootstrap đều chứa 0. App vì vậy là công cụ để nhìn và thu hẹp nơi cần xem, không phải máy báo động. Đồ án chỉ mô tả, không dự báo.")
    if study_log is not None:
        P(f"Mini user study với {study_log.participant.nunique()} người không chuyên: ở US1 (tìm 3 nước chịu ngoại lực lớn nhất) ATLAS chính xác và "
          f"nhanh hơn baseline ({_num(us1_s['atlas'], 2)} so với {_num(us1_s['baseline'], 2)} nước đúng trên 3); ở US2 (phán đoán bất ổn) ATLAS không "
          f"giúp người không chuyên ({_num(us2_s['atlas'], 2)} so với {_num(us2_s['baseline'], 2)}), và người tham gia tự nhận ra căn cứ lịch sử yếu.")
    else:
        todo(doc, "thêm 1 câu kết quả mini user study (3 người, định tính).")

    # ================================================================== chương 1
    H1("Chương 1. Bối cảnh và bài toán (rubric 1.1)")
    H2("1.1. Bối cảnh")
    P("Khủng hoảng tiền tệ ở các nền kinh tế mới nổi thường được theo dõi qua từng chuỗi thời gian: tỷ giá, dự trữ ngoại hối, lạm phát, "
      "cán cân vãng lai. Với 12 nước và nhiều biến, người xem phải mở hàng chục biểu đồ rời rạc và tự ghép chúng lại. Cách xem đó cũng khó tách "
      "phần do ngoại lực toàn cầu (chu kỳ tài chính toàn cầu, Rey 2015) khỏi phần do điểm yếu riêng của từng nước, và dễ nhìn lại với con mắt "
      "của người đã biết kết cục.")
    H2("1.2. Câu hỏi, người dùng và phạm vi")
    P("**Câu hỏi trung tâm:** Trước khi sụp đổ, các nền kinh tế đã ở đâu, và ngoại lực đã đẩy chúng tới đó như thế nào?")
    P("Câu hỏi được đặt từ vị trí của hai người dùng (chương 4): giám đốc rủi ro cần biết **ngoại lực đè lên ai, qua kênh nào**; chuyên viên cần "
      "biết **lịch sử nói gì** về trạng thái hiện tại của một nước. Cả hai chỉ được dùng những gì đã biết ở tháng ra quyết định.")
    P(f"Phạm vi: 12 nền kinh tế mới nổi, {per['start']} đến {per['end']}, theo tháng. Đồ án chỉ **mô tả**: cho thấy đồng biến động và trình tự "
      "thời gian, không chứng minh quan hệ nhân quả và không tuyên bố khả năng dự báo. Dự báo ngoài mẫu để dành cho nghiên cứu tiếp nối.")
    H2("1.3. Đóng góp")
    mk.bullets(doc, [
        "Ngoại lực tách theo kênh truyền dẫn: mỗi lực toàn cầu chỉ nhân với đúng một biến phơi nhiễm.",
        "Bản đồ trạng thái PCA theo tháng kèm Neighborhood Lift tính trên không gian gốc; đối tượng tương tự là giai đoạn lịch sử cụ thể, "
        "gọi tên được, kèm kết cục của nó.",
        "Chế độ Blind Replay không rò rỉ tương lai, áp dụng ở mọi module người dùng dựa vào để quyết định (Module 1, 2, 3, 5).",
        "Đánh giá theo vai: đứng ở vị trí từng người dùng, chạy thật ở hai tháng đặt trước và đối chiếu với điều xảy ra sau đó; kèm walkthrough "
        "và mini user study.",
    ])
    H2("1.4. Cấu trúc báo cáo")
    P("Chương 2 tổng quan tài liệu. Chương 3 dữ liệu, nhãn và chống rò rỉ. Chương 4 người dùng và nhiệm vụ. Chương 5 thiết kế trực quan. "
      "Chương 6 các loại dữ liệu đặc thù (chuỗi thời gian, không gian, phân phối, bất định). Chương 7 kết quả khám phá. Chương 8 đánh giá mức "
      "đáp ứng hai user story. Chương 9 thảo luận, giới hạn và kết luận.")

    # ================================================================== chương 2
    H1("Chương 2. Tổng quan nghiên cứu")
    todo(doc, "mô tả các bài dựa trên tóm tắt và thông tin xuất bản đã đối chiếu (docs/ra_soat_nguon.md); đọc toàn văn trước khi nộp.")
    H2("2.1. Hệ thống cảnh báo sớm khủng hoảng tiền tệ")
    P("Hướng \"tín hiệu\" của Kaminsky, Lizondo và Reinhart (1998) theo dõi một nhóm chỉ báo và phát tín hiệu khi chỉ báo vượt ngưỡng trước "
      "khủng hoảng. Eichengreen, Rose và Wyplosz (1996) đưa ra chỉ số áp lực thị trường ngoại hối gồm biến động tỷ giá, lãi suất và dự trữ. "
      "Đồ án dùng dạng hai thành phần của Kaminsky, Lizondo và Reinhart (1998): tỷ giá và dự trữ, có trọng số theo tỷ lệ độ lệch chuẩn. Ở các "
      "nền kinh tế mới nổi, lãi suất thị trường theo tháng thường thiếu hoặc bị điều tiết hành chính, nên các nghiên cứu theo hướng này bỏ thành "
      "phần lãi suất. Bussière và Fratzscher (2006) tách riêng giai đoạn hậu khủng hoảng để tránh lẫn với giai đoạn yên ổn; đồ án cũng không coi "
      "tháng khủng hoảng và 6 tháng sau là \"bình thường\". Boonman và cộng sự (2019) dùng dữ liệu thời gian thực và cho thấy cảnh báo dựa trên "
      "giá trị dự báo của chỉ báo kém hơn cảnh báo dựa trên số liệu mới nhất đã có; Ostrensky và da Frota (2023) chỉ ra nhiều nghiên cứu báo độ chính xác quá cao vì bỏ qua tự tương "
      "quan và độ trễ công bố dữ liệu. Hai bài này gần với nguyên tắc của đồ án: biến năm chỉ xuất hiện từ tháng được công bố.")
    H2("2.2. Bản đồ trạng thái và phân cụm khủng hoảng")
    P("Sarlin và Peltonen (2013) dùng bản đồ tự tổ chức (SOM) để vẽ trạng thái ổn định tài chính của nhiều nước theo thời gian, phân biệt "
      "tiền khủng hoảng, khủng hoảng, hậu khủng hoảng và yên ổn. Araújo và Louçã (2007) đo động học của các cuộc sụp đổ trên thị trường cổ phiếu "
      "S&P 500 bằng hình học của không gian thị trường; Göbel và Araújo (2020) phân cụm để tìm các chỉ báo tách nước khủng hoảng khỏi nước không "
      "khủng hoảng. Đồ án đi theo ý tưởng bản đồ và quỹ đạo, nhưng dùng PCA theo tháng và đo \"vùng nguy hiểm\" bằng Neighborhood Lift tính trên "
      "không gian gốc, vì bản chiếu 2D làm méo khoảng cách.")
    H2("2.3. Chu kỳ tài chính toàn cầu và rủi ro địa chính trị")
    P("Rey (2015) lập luận rằng chu kỳ tài chính toàn cầu chi phối dòng vốn và giá tài sản bất kể chế độ tỷ giá, là lý do để tách ngoại lực khỏi "
      "chỉ báo nội tại. Chỉ số rủi ro địa chính trị của Caldara và Iacoviello (2022) cung cấp chuỗi GPR riêng từng nước, dùng trực tiếp làm một kênh ngoại lực.")
    H2("2.4. Định vị đồ án")
    mk.table(doc, ["Khía cạnh", "Nghiên cứu đã có", "CRISIS ATLAS bổ sung"], [
        ["Ngoại lực", "Gộp chung với chỉ báo nội tại", "Tách theo kênh truyền dẫn"],
        ["Bản đồ và quỹ đạo", "SOM theo quý", "PCA theo tháng + Neighborhood Lift"],
        ["Đối tượng tương tự", "Ô trên lưới SOM / cụm quốc gia", "Giai đoạn lịch sử cụ thể, gọi tên được, kèm kết cục"],
        ["Kiểm chứng với con người", "Không có", "Blind Replay không rò rỉ, đánh giá theo vai, walkthrough, mini user study"],
    ], [4, 5.5, 6.5])
    mk.caption(doc, "Bảng 2.4. Định vị đồ án so với nghiên cứu đã có")

    # ================================================================== chương 3
    H1("Chương 3. Dữ liệu (rubric 1.1, 2.3)")
    H2("3.1. Nguồn và phân loại dữ liệu")
    P(f"Quốc gia: {', '.join(mk.COUNTRIES)} (12 nước). Giai đoạn {per['start']} đến {per['end']}, theo tháng. Sáu nguồn công khai: IMF, World Bank, "
      "BIS, FRED, chỉ số GPR của Caldara–Iacoviello và chỉ số Chinn–Ito; dữ liệu không đưa lên git và dựng lại được bằng scripts/download_data.py "
      "(các file phải tải tay ghi ở data/external/README.md). Việt Nam chỉ là ca minh họa, không vào phân tích chính.")
    P("Ba chỗ dùng nguồn thay thế, ghi trong config/sources.yaml: nợ ngắn hạn của Hàn Quốc, Malaysia, Chile lấy từ yêu cầu của ngân hàng báo cáo "
      "BIS vì WDI không có; lạm phát Argentina dùng chỉ số giảm phát GDP vì không có CPI trước 2017; tín dụng tư nhân dùng chuỗi FD.AST.PRVT.GD.ZS "
      "vì đầy đủ cho cả 12 nước.")
    P("Mỗi biến được phân theo thang đo (định danh, thứ tự, khoảng, tỉ lệ) và hai kiểu riêng của môn học là thời gian và không gian. Nhóm: "
      "G = lực toàn cầu, B = phơi nhiễm, V = dễ tổn thương, R = chống chịu.")
    mk.table(doc, list(catalog.COLUMNS), [list(r) for r in catalog.VARIABLES], [4.4, 1.3, 2.3, 3.6, 2.2, 2.2], font_pt=9)
    mk.caption(doc, "Bảng 3.1. Danh mục biến (nguồn: app trang 8, viz/catalog.py)")
    H2("3.2. Quy trình từ dữ liệu thô đến sản phẩm")
    P("Tải về → làm sạch → căn độ trễ công bố → nhãn EMP → không gian trạng thái → Neighborhood Lift → app năm module. Mọi tham số (giai đoạn, "
      "ngưỡng, k, làn sóng, ma trận kênh) nằm trong config/settings.yaml.")
    mk.picture(doc, "item3_pipeline_light.jpg", "Hình 3.2. Quy trình từ dữ liệu thô đến dashboard")
    H2("3.3. Ma trận kênh truyền dẫn")
    ch = cfg["transmission_channels"]
    force_vi = {"d_fed_funds": "Δ lãi suất Fed", "dlog_usd_neer": "Δlog sức mạnh USD", "vix": "VIX", "dlog_brent": "Δlog giá dầu",
                "gpr_country": "Rủi ro địa chính trị (GPR riêng từng nước)"}
    expo_vi = {"st_ext_debt_to_reserves": "Nợ nước ngoài ngắn hạn / dự trữ", "chinn_ito_kaopen": "Mở cửa tài khoản vốn Chinn–Ito (ka_open, 0–1)",
               "net_fuel_imports_signed": "Nhập khẩu ròng nhiên liệu / GDP (có dấu)", None: "Không nhân"}
    mk.table(doc, ["Lực toàn cầu", "Nhân với", "Cơ chế"], [[force_vi[v["force"]], expo_vi[v["exposure"]], v["mechanism"]] for v in ch.values()], [4, 5, 7])
    mk.caption(doc, "Bảng 3.3. Ma trận kênh truyền dẫn (nguồn: config/settings.yaml)")
    mk.formula(doc, mk.FORMULAS[0])
    P("Mỗi lực toàn cầu chỉ nhân với đúng một biến phơi nhiễm, chốt từ đầu, để người xem biết ô màu nào đến từ cơ chế nào. Đây là chỉ báo theo giả "
      "thuyết về cơ chế, không phải hệ số nhân quả. Kênh VIX dùng chỉ số mở cửa vốn ở dạng 0–1 (ka_open) vì dạng chuẩn hóa có giá trị âm làm VIX "
      "đổi dấu ở các nền kinh tế đóng cửa.")
    H2("3.4. Nhãn: chỉ số áp lực ngoại hối (EMP)")
    mk.formula(doc, mk.FORMULAS[1])
    emp = cfg["labels"]["emp"]
    P(f"Dạng hai thành phần của Kaminsky, Lizondo và Reinhart (1998). Hệ số σ của tỷ giá và dự trữ tính riêng từng nước trên giai đoạn hiệu chỉnh "
      f"({per['start']} đến {per['calibration_end']}); ngưỡng của mỗi nước là trung bình cộng {emp['threshold_main']:.0f} lần độ lệch chuẩn của EMP "
      f"trong giai đoạn đó (một phía). Đợt cách nhau dưới {emp['merge_gap_months']} tháng được gộp; tháng khủng hoảng và "
      f"{emp['post_crisis_exclusion_months']} tháng sau không tính là \"bình thường\"; tháng tiền khủng hoảng là "
      f"{cfg['labels']['pre_crisis_horizon_months']} tháng trước khởi phát. Ngưỡng {emp['threshold_main']:.0f}σ là kịch bản chính; "
      f"{emp['threshold_sensitivity']:.0f}σ chỉ dùng cho độ nhạy và không đổi để có thêm sự kiện. Kết quả: {n3} đợt ở 3σ và {n2} đợt ở 2σ.")
    P(f"Đối chiếu tạm với 24 sự kiện nổi tiếng viết tay từ trước khi xem kết quả: khớp {R.known3[0]}/{R.known3[1]} ở 3σ và {R.known2[0]}/{R.known2[1]} ở 2σ.")
    if R.lvc is not None:
        tol = cfg["labels"]["cross_check"]["lv_tolerance_years"]
        last = cfg["labels"]["cross_check"]["lv2018_last_year"]
        n_a, n_a3 = len(R.lvc), int((R.lvc.emp3_near != "").sum())
        n_a23 = int(((R.lvc.emp3_near != "") | (R.lvc.emp2_near != "")).sum())
        n_b, n_b3 = len(R.lvc_emp), int((R.lvc_emp.lv_start_near != "").sum())
        P(f"**Đối chiếu với Laeven và Valencia 2018 (khủng hoảng tiền tệ theo năm, 1970–{last}).** Quy tắc ghép đặt trước: khởi phát EMP nằm trong "
          f"±{tol} năm quanh năm L&V. Trong {per['start'][:4]}–{last}: {n_a3}/{n_a} khủng hoảng tiền tệ của 12 nước có đợt EMP 3σ gần ({n_a23}/{n_a} nếu "
          f"tính 2σ); ngược lại {n_b3}/{n_b} đợt EMP 3σ có khủng hoảng L&V gần. Hai bên khác định nghĩa (L&V theo mức mất giá trong năm; EMP theo tháng, "
          "ngưỡng riêng từng nước, có dự trữ), nên đây là đối chiếu mô tả, L&V không phải đáp án. Trang \"Đối chiếu nhãn\" cho thấy bốn kiểu lệch, đều do "
          "định nghĩa: mất giá dàn trải trong năm (Brazil, Nam Phi 2015); ngưỡng riêng nhỏ ở nước ít biến động (Ấn Độ, Chile); đợt do dự trữ giảm chứ "
          "không do tỷ giá; và các đợt tỷ giá tăng mạnh mà L&V theo năm không ghi (nhóm 10/2008).")
        P("**Ca Chile 8/2007 đã xác minh nguyên nhân.** Dự trữ giảm 15% trong một tháng khi tỷ giá đứng yên. Theo bản tin tháng 11/2007 của Ngân hàng "
          "Trung ương Chile (tr. 99), dự trữ tháng đó giảm 2.819 triệu USD, trong đó 2.726 triệu do ngân hàng thương mại rút tiền gửi đô la tại ngân "
          "hàng trung ương; mua bán ngoại tệ với ngân hàng bằng 0. Nhãn đúng công thức nhưng không phản ánh áp lực lên đồng peso: đây là ví dụ cụ thể "
          "cho điểm yếu của thành phần dự trữ (mục 9.2). Nhãn giữ nguyên. Chi tiết: docs/case_doi_chieu_nhan_LV.md.")
        mk.picture(doc, "case_lv_overview_light.jpg", "Hình 3.4. Mỗi sự kiện một điểm: tỷ giá tăng nhiều nhất trong 12 tháng và EMP cao nhất so với ngưỡng 3σ",
                   width_cm=14)
    H2("3.5. Dữ liệu thiếu và cách xử lý (rubric 2.3)")
    P("Ô nào thiếu được phân loại thành bốn trạng thái: có dữ liệu, thay thế bằng chuỗi khác, chưa công bố tại tháng đó và thiếu thật. Biến năm "
      "chỉ xuất hiện từ tháng công bố (độ trễ ghi trong config), chỉ điền xuôi, không nội suy ngược, để Blind Replay không dùng thông tin chưa có.")
    mk.picture(doc, "item3_coverage_light.jpg", "Hình 3.5a. Độ phủ dữ liệu theo nước, biến và thời gian")
    mk.picture(doc, "item3_missing_vnm_light.jpg", "Hình 3.5b. Dữ liệu thiếu của một nước (Việt Nam)")
    H2("3.6. Chống rò rỉ tương lai")
    lags = cfg["anti_leakage"]["annual_publication_lag_months"]
    mk.bullets(doc, [
        "Không dùng thông tin trong cửa sổ tương lai dùng để tính nhãn.",
        f"Biến năm chỉ xuất hiện từ tháng được công bố (độ trễ: WDI {lags['wdi']} tháng, tổ hợp BIS {lags['bis_composite']} tháng, Chinn–Ito "
        f"{lags['chinn_ito']} tháng; chỉ điền xuôi). Blind Replay vì vậy là \"phát lại giả thời gian thực\", vì không có dữ liệu theo phiên bản công bố.",
        f"Chuẩn hóa và PCA của Blind Replay fit đến hết {per['calibration_end'][:4]} rồi đóng băng.",
        "Tháng khủng hoảng và 6 tháng sau không tính là \"bình thường\".",
    ], numbered=True)
    P("**Chế độ Blind Replay ở mọi module người dùng dựa vào.** Khi đi qua app bằng vai từng người dùng (mục 8.5), ba chỗ rò rỉ được tìm ra và sửa: "
      "Module 1 và 2 vẫn vẽ toàn lịch sử với z-score toàn lịch sử ở chế độ Blind; Module 3 vẫn hiện mọi điểm đến 2024 và ghi pha của tháng đang xem "
      "(\"Tiền khủng hoảng\", tức lộ kết cục). Nay ở chế độ Blind, Module 1 và 2 đứng ở tháng cuối của khoảng đã chọn, Module 3 đứng ở tháng hiện tại "
      "của quỹ đạo; không tháng nào sau đó, chuẩn hóa đóng băng, pha của 12 tháng gần nhất là \"Chưa biết kết quả\". Có test kiểm: đổi hẳn dữ liệu "
      "tương lai thì những gì người dùng thấy không đổi. Module 4 vẽ mọi làn sóng nên chưa có chế độ này (mục 9.2).")
    H2("3.7. Không gian trạng thái, PCA và Neighborhood Lift")
    lf, ft = cfg["lift"], cfg["features"]
    P("Ba không gian đặc trưng được so trong ablation: **B** nội tại (dễ tổn thương V và chống chịu R), **C** ngoại lực hiệu dụng (năm kênh của "
      "Bảng 3.3), **D** = C + B. Không gian G (bốn lực toàn cầu thô) chỉ báo cáo riêng. Mỗi nhóm có trọng số bằng nhau; chuẩn hóa chung cho mọi "
      f"nước (có bản chuẩn hóa từng nước để so), cắt ở ±{ft['zscore_clip']:.0f} sau z-score, lạm phát và GPR qua asinh để nén đuôi dày.")
    mk.formula(doc, mk.FORMULAS[2])
    P(f"Neighborhood Lift của một điểm là tỷ lệ các láng giềng (k gần nhất) có khủng hoảng trong {cfg['labels']['pre_crisis_horizon_months']} tháng "
      "tới, chia cho tỷ lệ nền π. Láng giềng tính trên **không gian gốc**, không trên bản chiếu 2D. Loại láng giềng cùng nước trong "
      f"±{lf['exclude_same_country_months']} tháng và cùng làn sóng; làn sóng của một dòng là làn sóng của đợt khởi phát kế tiếp (quy tắc chính), làn "
      "sóng theo lịch là độ nhạy. Ở Blind Replay dòng truy vấn chỉ dùng làn sóng theo lịch và láng giềng phải có kết quả đã quan sát được. "
      f"k = {', '.join(str(k) for k in lf['k_values'])}, mặc định {lf['k_default']}; không hiển thị Lift khi ít hơn {lf['min_neighbors']} láng giềng có nhãn.")
    P(f"PC1 và PC2 giữ {_num(R.pc12, 1)}% phương sai, độ tin cậy của bản chiếu là {_num(R.trust)} (1 là hoàn hảo); con số này luôn hiển thị dưới bản đồ.")

    # ================================================================== chương 4
    H1("Chương 4. Người dùng và nhiệm vụ (rubric 1.2, 1.3)")
    H2("4.1. Hai user story")
    for sid, s in stories.USER_STORIES.items():
        H3(f"{sid} · {s['role']} ({s['level']})")
        P(f"“{s['text']}”")
        P(f"**Việc cần làm:** {stories.ROLE_SCENARIOS[sid]['job']}")
        P(f"**Module đáp ứng:** {s['modules']}.")
    H2("4.2. Trừu tượng hóa dữ liệu và nhiệm vụ (khung Munzner)")
    mk.table(doc, ["Dữ liệu", "Nhiệm vụ", "Kênh thị giác"], [
        ["Bảng đa biến quốc gia × tháng (12 × 360); chuỗi thời gian; sự kiện khởi phát",
         "Khám phá: ngoại lực tích tụ khi nào, nước nào phơi nhiễm nhiều (US1)", "Màu phân kỳ trên heatmap; vị trí trên trục chung"],
        ["Điểm trong không gian 2D theo pha, quỹ đạo của một nước", "So sánh trạng thái hiện tại với lịch sử (US2)",
         "Vị trí, màu và hình dạng marker theo pha; đuôi mờ của quỹ đạo"],
        ["Các làn sóng quanh tháng khởi phát (−24 đến +12 tháng)", "So sánh hình dạng giữa các làn sóng (US2)", "Small multiples cùng thang đo"],
        ["Một tháng trong quá khứ với dữ liệu bị che", "Phán đoán rồi đối chiếu kết quả (US2)", "Thanh trượt thời gian, nút mở kết quả"],
    ], [5.5, 5, 5.5], font_pt=10)
    mk.caption(doc, "Bảng 4.2. Dữ liệu, nhiệm vụ và kênh thị giác")
    H2("4.3. Chọn nhóm biểu đồ cho từng story")
    for sid in stories.USER_STORIES:
        mk.table(doc, list(stories.CHOICE_COLUMNS), [list(r) for r in stories.CHART_CHOICES[sid]], [3.1, 2.9, 2.5, 3.1, 4.4], font_pt=9)
        mk.caption(doc, f"Bảng 4.3 ({sid}). Câu hỏi của người dùng → dữ liệu → nhóm biểu đồ → lý do")
    H2("4.4. Wireframe")
    for sid in stories.USER_STORIES:
        name, label = stories.WIREFRAMES[sid]
        mk.picture(doc, name, f"Hình 4.4 ({sid}). {label}")

    # ================================================================== chương 5
    H1("Chương 5. Thiết kế trực quan (rubric 1.3, 2.1)")
    H2("5.1. Năm module và liên kết")
    modules = [
        ("Module 1 · Global Force Spectrum", "Ngoại lực tích tụ khi nào? (US1)",
         "Heatmap 5 lực × 360 tháng, màu phân kỳ theo z-score; Fed, USD, dầu hiển thị thay đổi 12 tháng để thấy khối tích tụ.", "item1_m1_light.jpg"),
        ("Module 2 · Exposure Matrix", "Ai hứng đòn nặng nhất, qua kênh nào? (US1)",
         "Heatmap 12 nước × tháng của ngoại lực hiệu dụng, một tab mỗi kênh; bản đồ thế giới chạy ngoại tuyến; danh sách theo dõi.", "item6_map_2008-10_light.jpg"),
        ("Module 3 · Economic State Space", "Trạng thái hiện tại so với lịch sử ra sao? (US2)",
         "PCA 2D, ba lớp (pha, mật độ, Lift), quỹ đạo có đuôi mờ; dưới bản đồ có phương sai giữ lại, độ tin cậy, đường Lift kèm dải theo k.", "item1_m3_light.jpg"),
        ("Module 4 · Crisis Fingerprint", "Các làn sóng giống hay khác nhau? (US2)",
         "Small multiples −24 đến +12 tháng quanh khởi phát, cùng thang đo; chế độ \"Nặng vs chỉ vượt 2σ\".", "item1_m4_light.jpg"),
        ("Module 5 · Blind Replay", "Nếu đứng ở quá khứ, ta có nhận ra không? (US2)",
         "Thanh trượt từ 2006, che tương lai; ba tab (chuỗi thời gian, bản đồ trạng thái, giai đoạn tương tự); người xem đánh dấu rồi mới mở kết quả.",
         "item2_m5_labels_light.jpg"),
    ]
    for k, (name, q, enc, img) in enumerate(modules, start=1):
        H3(name)
        P(f"**Câu hỏi:** {q}")
        P(f"**Encoding:** {enc}")
        mk.picture(doc, img, f"Hình 5.1.{k}. {name}", width_cm=14)
    P("Khoảng thời gian và quốc gia đang chọn dùng chung cho các trang; bấm một nước ở bản đồ hay một điểm ở bản đồ trạng thái đổi nước đang chọn "
      "và làm sáng hàng của nước đó ở Module 2. **Historical Atlas** fit trên toàn lịch sử, dùng để phân tích hồi cứu; **Blind Replay** đóng băng "
      f"đến {per['calibration_end']} và chỉ dùng thông tin có tại tháng đang xem (mục 3.6).")
    H2("5.2. Công cụ cho từng vai")
    wc = cfg["us1_watch"]
    P(f"**Cho US1, danh sách theo dõi (Module 2, dưới bản đồ).** Ngoại lực theo kênh là thay đổi theo tháng nên một tháng lẻ rất nhiễu; mỗi ô là áp "
      f"lực dương trung bình trong {wc['window_months']} tháng tính đến hết tháng đang xem. Nước được xếp theo số kênh mà nó nằm trong {wc['top']} nước "
      "đầu, rồi theo thứ hạng trung bình; không so z giữa các kênh vì mỗi kênh một thang (nếu so, chỉ số địa chính trị của Hàn Quốc lấn át mọi kênh "
      "khác). Đầu ra là một danh sách ngắn cần xem kỹ, kèm kênh gây áp lực; không phải xác suất khủng hoảng.")
    P("**Cho US2, kết cục của giai đoạn tương tự và ghi chú bằng chứng (Blind Replay).** Bảng 5 giai đoạn tương tự cho biết mỗi giai đoạn có khởi "
      "phát hay không, sau bao lâu, và áp lực ngoại hối lên cao tới đâu so với ngưỡng 3σ trong 12 tháng sau nó; tất cả đều đã xảy ra trước tháng "
      "đang xem. Nút \"Tải ghi chú bằng chứng\" xuất một trang Markdown có Lift kèm dải qua k, bảng giai đoạn tương tự và các giới hạn phải nêu, để "
      "đưa thẳng vào báo cáo cảnh báo.")
    todo(doc, "chèn ảnh Module 2 ở chế độ Blind Replay (danh sách theo dõi, đứng ở 2018-02) và bảng giai đoạn tương tự của Argentina 2018-02 "
              "(danh sách ảnh cần chụp ở docs/khung_v3_slide_bao_cao.md mục 4).")
    H2("5.3. Thuộc tính tiền chú ý và nguyên lý Gestalt")
    mk.table(doc, list(stories.PREATTENTIVE_COLUMNS), [list(r) for r in stories.PREATTENTIVE], [3.4, 7.4, 5.2], font_pt=9)
    mk.caption(doc, "Bảng 5.3a. Thuộc tính tiền chú ý được dùng trong app")
    mk.table(doc, list(stories.GESTALT_COLUMNS), [list(r) for r in stories.GESTALT], [3.4, 7.4, 5.2], font_pt=9)
    mk.caption(doc, "Bảng 5.3b. Nguyên lý Gestalt được dùng trong app")
    for name, label in stories.EXAMPLE_IMAGES.values():
        mk.picture(doc, name, "Hình. " + label, width_cm=13)
    H2("5.4. Màu HSL, trắng đen và người mù màu (rubric 2.1)")
    P("Mọi màu định nghĩa bằng HSL trong viz/colors.py. Thang phân kỳ xanh dương (thấp) – cam (cao) có độ sáng CIELAB đối xứng quanh điểm giữa; "
      "bốn pha có độ sáng khác nhau ít nhất 19,9 L* và marker khác nhau để in xám vẫn phân biệt được. Màu đỏ sẫm dành riêng cho khủng hoảng và "
      "ngưỡng 3σ. Kiểm tra bằng mô phỏng Machado (2009) và ảnh xám (scripts/check_palette.py); chưa kiểm chứng bằng giấy in hay người mù màu thật.")
    mk.picture(doc, "palette_check.png", "Hình 5.4. Kiểm tra bảng màu: bình thường, các dạng mù màu, thang xám")
    H2("5.5. Tỷ lệ dữ liệu-mực và bảng quyết định thiết kế (rubric 2.1)")
    P("Mỗi dòng ghi lỗi của bản trước, quyết định thiết kế và lý do; bản đầy đủ nằm ở trang Before/After của app.")
    mk.table(doc, ["Lỗi của bản trước", "Quyết định thiết kế", "Lý do"], [list(r) for r in beforeafter.DECISIONS], [5, 5.5, 5.5], font_pt=9)
    mk.caption(doc, "Bảng 5.5. Bảng quyết định thiết kế")
    for name, label in [("item2_beforeafter_pair2_light.jpg", "Hình 5.5a. Cặp trước/sau 2"),
                        ("item2_beforeafter_pair4_light.jpg", "Hình 5.5b. Cặp trước/sau 4")]:
        mk.picture(doc, name, label, width_cm=14)

    # ================================================================== chương 6
    H1("Chương 6. Các loại dữ liệu đặc thù (rubric 2.2, 2.3)")
    H2("6.1. Chuỗi thời gian")
    P("Module 1 là heatmap 5 lực × 360 tháng; Module 4 là small multiples quanh tháng khởi phát; Module 3 có đường Lift theo thời gian kèm dải theo k.")
    mk.picture(doc, "item1_m4_light.jpg", "Hình 6.1. Module 4: các làn sóng quanh tháng khởi phát", width_cm=14)
    H2("6.2. Dữ liệu không gian")
    P("Bản đồ 12 nước chạy ngoại tuyến (đa giác Natural Earth 110m đóng gói trong repo, miền công cộng), liên kết với heatmap của Module 2: bấm một "
      "nước thì hàng của nước đó sáng lên. Viền đỏ sẫm đánh dấu nước khởi phát trong tháng.")
    mk.picture(doc, "item6_map_2024-12_dark.jpg", "Hình 6.2. Bản đồ tháng 12/2024 (theme tối)", width_cm=14)
    H2("6.3. Phân phối")
    P("Phân phối EMP của 12 nước vẽ chung thang trục, kèm vạch trung bình, ngưỡng 3σ, 2σ và tô riêng giai đoạn hiệu chỉnh 1995–2005. Phân phối "
      "Lift của tháng tiền khủng hoảng so với tháng bình thường vẽ cho ba không gian B, C, D.")
    mk.picture(doc, "item4_emp_distribution_light.jpg", "Hình 6.3a. Phân phối EMP của 12 nước")
    mk.picture(doc, "item4_lift_distribution_dark.jpg", "Hình 6.3b. Phân phối Neighborhood Lift, tháng tiền khủng hoảng và bình thường")
    H2("6.4. Bất định và khoảng tin cậy")
    P("Forest plot lấy từ reports/ablation_bootstrap.csv (mục 7.3). Module 3 hiển thị Lift kèm dải theo k và ẩn Lift khi thiếu láng giềng tối "
      "thiểu; Module 4 cảnh báo ô chỉ có 1–2 đợt; ghi chú bằng chứng của Blind Replay luôn kèm dải Lift và giới hạn.")
    mk.picture(doc, "item5_m3_lift_k_light.jpg", "Hình 6.4. Module 3: Lift theo thời gian, dải theo k", width_cm=14)

    # ================================================================== chương 7
    H1("Chương 7. Kết quả khám phá")
    H2("7.1. Ngoại lực tích tụ trước các làn sóng")
    P("Ở Module 1, thay đổi 12 tháng làm các đợt Fed thắt chặt 2004–06, 2017–18 và 2022 hiện thành khối liền. Đợt 2017–18 là lực nhỏ: từ 6/2017 "
      f"đến 8/2018 Fed chỉ nâng từ {_num(fed['a17'])}% lên {_num(fed['b18'])}%, z cao nhất khoảng {_num(fed['z18'])}; đợt 2022–23 nâng từ "
      f"{_num(fed['a22'])}% lên {_num(fed['b23'])}%, z lên tới {_num(fed['z22'])}. Chuỗi lãi suất Fed gần như phẳng năm 2013, nên cú sốc 2013 (taper "
      "tantrum, nằm ở lợi suất dài hạn) không hiện ra ở lực này.")
    mk.picture(doc, "item1_m1_light.jpg", "Hình 7.1. Module 1: năm lực toàn cầu theo tháng, thay đổi 12 tháng", width_cm=14)
    H2("7.2. Ai hứng đòn, qua kênh nào")
    P("Lực nhỏ năm 2017–18 không chia đều: ở mọi tháng Fed tăng lãi suất, hai hàng đậm nhất của kênh Fed × nợ ngắn hạn/dự trữ là Argentina và Thổ "
      f"Nhĩ Kỳ, hai nước có nợ ngắn hạn so với dự trữ cao nhất (trung bình {w18['ARG']:.0f}% và {w18['TUR']:.0f}%, so với {w18['BRA']:.0f}% của Brazil). "
      "Tháng 8/2018 cả hai khởi phát một đợt 3σ; Nam Phi, đứng thứ ba, vượt 2σ cùng tháng. Đợt 2022–23 mạnh hơn nhiều nhưng ở ngưỡng 3σ chỉ có Chile "
      "(6/2022) và Argentina (12/2023) khởi phát: lực lớn không tự kéo theo đổ vỡ. Tháng 10/2008, bản đồ đánh dấu đúng 6 nước khởi phát trong tháng và "
      "kênh VIX tô đậm các nước mở cửa vốn; kênh giá dầu cho nước nhập khẩu và xuất khẩu nhiên liệu ngược màu nhau. Đây là trùng khớp mô tả, không phải nhân quả.")
    mk.picture(doc, "item6_map_2008-10_light.jpg", "Hình 7.2. Bản đồ tháng 10/2008: viền đỏ sẫm là nước khởi phát trong tháng", width_cm=14)
    H2("7.3. Bản đồ trạng thái và ablation")
    d_h, d_b = R.row("D", "historical"), R.row("D", "blind")
    P(f"Bản chiếu 2D giữ {_num(R.pc12, 1)}% phương sai (độ tin cậy {_num(R.trust)}). Tháng tiền khủng hoảng chồng lên tháng bình thường. Với không "
      f"gian D, AUC mô tả của Lift là {_num(float(d_h.auc))} (historical) và {_num(float(d_b.auc))} (blind), chỉ hơi trên 0,5: không có vùng tiền "
      "khủng hoảng tách bạch. Bản đồ giúp xem quỹ đạo và giai đoạn tương tự, không giúp khoanh vùng nguy hiểm.")
    mk.picture(doc, "item1_m3_light.jpg", "Hình 7.3a. Module 3: bản đồ trạng thái theo pha", width_cm=14)
    rows = []
    for mode in ("historical", "blind"):
        for sp, desc in (("B", "Nội tại (V, R)"), ("C", "Ngoại lực hiệu dụng"), ("D", "C + B"), ("G", "Lực toàn cầu thô (riêng)")):
            r = R.row(sp, mode)
            rows.append([mode, sp, desc, f"{_num(float(r.lift_pre))} ({_num(float(r.lift_pre_min))}–{_num(float(r.lift_pre_max))})",
                         _num(float(r.lift_normal)), _num(float(r["diff"]), 2, True), _num(float(r.auc)), f"{int(r.n_pre)} / {int(r.n_normal)}"])
    mk.table(doc, ["Chế độ", "Không gian", "Đặc trưng", "Lift tháng pre (khoảng qua k)", "Lift tháng normal", "Hiệu", "AUC mô tả", "n pre / normal"],
             rows, [1.9, 1.5, 3.2, 3.2, 1.7, 1.4, 1.5, 1.6], font_pt=9)
    mk.caption(doc, "Bảng 7.3a. Kết quả ablation, 3σ, quy tắc onset (nguồn: reports/ablation_summary.csv)")
    pairs = [[mode, pair, R.ci_text(mode, "ep_cluster", pair), R.ci_text(mode, "wave_cluster", pair)]
             for mode in ("historical", "blind") for pair in ("C − B", "D − B", "D − C")]
    mk.table(doc, ["Chế độ", "Cặp", "Theo cụm đợt: hiệu [khoảng bootstrap 95%]", "Theo cụm làn sóng: hiệu [khoảng bootstrap 95%]"],
             pairs, [2.2, 1.8, 6, 6], font_pt=9)
    mk.caption(doc, "Bảng 7.3b. Chênh lệch giữa các không gian, bootstrap theo cụm (nguồn: reports/ablation_bootstrap.csv)")
    lo_cb_e, lo_cb_w = R.ci("historical", "ep_cluster", "C − B")[1], R.ci("historical", "wave_cluster", "C − B")[1]
    lo_db_e, lo_db_w = R.ci("historical", "ep_cluster", "D − B")[1], R.ci("historical", "wave_cluster", "D − B")[1]
    P(f"Ở chế độ historical, **C − B = {_num(h_cb, 2, True)}** với cận dưới bootstrap {_num(lo_cb_e, 2, True)} theo cụm đợt và "
      f"{_num(lo_cb_w, 2, True)} theo cụm làn sóng. D − B cũng dương ({_num(h_db, 2, True)}) với cận dưới {_num(lo_db_e, 4, True)} và "
      f"{_num(lo_db_w, 4, True)}, nhưng **hiệu Lift của D chỉ {_num(R.diff('D', 'historical'), 2, True)}**: chênh lệch D − B chủ yếu đến từ hiệu âm "
      f"của B ({_num(R.diff('B', 'historical'), 2, True)}). Hai khoảng của D − C đều chứa 0. Ở chế độ blind, đúng điều kiện của hai người dùng, mọi "
      "khoảng trong bảng đều chứa 0.")
    mk.picture(doc, "item5_forest_dark.jpg", "Hình 7.3b. Forest plot các cặp C − B, D − B, D − C (bootstrap)", width_cm=14)
    H2("7.4. Dấu vân tay các làn sóng")
    P("Số đợt 3σ theo làn sóng: " + ", ".join(f"{w}: {int(cnt[w])}" for w in ("1997", "2008", "2013", "2018", "2020", "2022") if w in cnt)
      + f"; ngoài mọi làn sóng đã định nghĩa: {int(cnt.get('none', 0))} trên {n3}. Các ô 2013, 2018, 2020 và 2022 chỉ có 1–2 đợt nên đường trung bình "
      "là số liệu của một hai trường hợp, và giao diện cảnh báo điều đó. Chế độ \"Nặng vs chỉ vượt 2σ\" so đợt 3σ với các đợt chỉ vượt 2σ, hai nhóm "
      "không chung đợt nào: 1997 tích tụ dần ở cả hai nhóm, 2020 ập đến cùng cú sốc.")
    H2("7.5. Phân tích độ nhạy")
    rows = []
    for label, kw in (("Chính: 3σ, quy tắc onset", {}), ("Quy tắc làn sóng theo lịch (calendar)", {"rule": "calendar"}),
                      ("Biến thể nghiêm: loại mọi nước trong ±6 tháng", {"strict": True}), ("Ngưỡng 2σ", {"label": "2s"})):
        for mode in ("historical", "blind"):
            if kw.get("strict") and mode == "blind":
                continue
            rows.append([label, mode] + [_num(R.diff(sp, mode, **kw), 2, True) for sp in ("B", "C", "D")])
    for mode in ("historical", "blind"):
        rows.append(["Bỏ tỷ giá và dự trữ theo tháng khỏi R", mode, _num(R.diff("B_nofx", mode), 2, True), "—", _num(R.diff("D_nofx", mode), 2, True)])
    mk.table(doc, ["Biến thể", "Chế độ", "B", "C", "D"], rows, [7, 2.4, 2, 2, 2], font_pt=9)
    mk.caption(doc, "Bảng 7.5. Hiệu Lift pre − normal trong các biến thể (nguồn: reports/ablation_summary.csv)")
    P("Ở historical C tách tốt hơn B trong mọi biến thể, nhưng độ lớn thay đổi nhiều; D tự nó gần 0 hoặc âm ở biến thể nghiêm và khi bỏ tỷ giá, "
      "dự trữ, nên D − B dương chủ yếu do B âm.")

    # ================================================================== chương 8
    H1("Chương 8. Đánh giá mức đáp ứng user story (rubric 2.3)")
    H2("8.1. Cách đánh giá")
    P("Đứng ở vị trí từng người dùng: việc họ cần làm → các bước trong app → đầu ra họ nhận được → điều họ vẫn không làm được → mức đáp ứng. Mỗi vai "
      f"được chạy thật ở hai tháng đặt trước theo câu chuyện Fed ({mon(now)} chính, {mon(contrast)} đối chiếu), chỉ dùng dữ liệu đến hết tháng đó; "
      "sau đó, tách riêng, đối chiếu với các đợt khởi phát trong 12 tháng sau (phần này dùng tương lai có chủ đích, chỉ để chấm). Đây là minh họa mô "
      "tả, không phải đánh giá khả năng dự báo. Bổ sung: walkthrough (mục 8.5) và mini user study 3 người (mục 8.6). Số liệu cùng nguồn với trang 11 "
      "\"Đáp ứng User Stories\" của app.")
    for sid, fn in (("US1", s1), ("US2", s2)):
        r = stories.ROLE_SCENARIOS[sid]
        H2(f"8.{2 if sid == 'US1' else 3}. {sid}, {stories.USER_STORIES[sid]['role']}")
        P(f"**Việc cần làm:** {r['job']}")
        P("**Các bước trong app:**")
        mk.bullets(doc, r["steps"], numbered=True)
        P(f"**Đầu ra:** {r['output']}")
        for m in (now, contrast):
            t = fn[m]["table"]
            mk.table(doc, list(t.columns), [[str(x) for x in row] for row in t.itertuples(index=False)], font_pt=9)
            mk.caption(doc, f"Bảng 8.{2 if sid == 'US1' else 3} ({mon(m)}). Chạy thật ở {mon(m)}; cột cuối là đối chiếu, dùng tương lai "
                            "(nguồn: crisis_atlas.analysis.role_scenarios, trang 11)")
        if sid == "US1":
            P(f"Ở {mon(now)}, danh sách có {nm(s1[now]['hit3'])} (khởi phát 3σ sau đó) và {nm(s1[now]['hit2'])} (chỉ vượt 2σ); {nm(s1[now]['quiet'])} "
              f"không có gì. Ở {mon(contrast)}, không nước nào trong danh sách khởi phát 3σ, còn "
              f"{', '.join(f'{names[c]} ({mon(d)})' for c, d in s1[contrast]['missed3'])} nằm ngoài danh sách.")
        else:
            thr = cfg["us2_role"]["warn_if_lift_lo_above"]
            P(f"Quy tắc đặt trước: cảnh báo khi cả dải Lift qua k nằm trên {_num(thr, 0)} (bằng tỷ lệ nền). Ở {mon(now)}: cảnh báo đúng "
              f"{nm(s2[now]['hit'])}; không cảnh báo nhưng khởi phát 3σ: {nm(s2[now]['missed'])}. Ở {mon(contrast)}: không cảnh báo nước nào và không "
              "nước nào trong danh sách khởi phát 3σ. Ghép hai vai ở 2018: danh sách của US1 có đủ ba nước bị áp lực, US2 giữ lại đúng Argentina nhưng "
              "loại Thổ Nhĩ Kỳ vì lịch sử của nó không giống các giai đoạn tiền khủng hoảng.")
        P("**Không làm được:**")
        mk.bullets(doc, r["cannot"])
        P(f"**Mức đáp ứng:** {r['level']}")
    H2("8.4. Bảng tiêu chí theo câu chữ của story")
    P("Mức: \"Đủ\" khi có module trả lời được và có bằng chứng; \"Một phần\" khi trả lời được nhưng có giới hạn đã nói rõ; \"Chưa đạt\" khi "
      "user study cho thấy giao diện chưa giúp được người dùng.")
    for sid in stories.USER_STORIES:
        mk.table(doc, list(stories.EVAL_COLUMNS), [list(r) for r in stories.EVALUATION[sid]], [4, 3.6, 2, 6.4], font_pt=9)
        mk.caption(doc, f"Bảng 8.4 ({sid}). Tiêu chí, module, mức đáp ứng và bằng chứng")
    H2("8.5. Walkthrough trước khi có người dùng")
    P("Hai vòng đi qua app trước khi có người tham gia: theo từng nhiệm vụ của user study (cognitive walkthrough, docs/danh_gia_walkthrough.md) và "
      "theo từng vai (chương này). Người đánh giá là người làm đồ án, nên dễ bỏ sót chỗ khó hiểu; kết quả bổ sung cho người dùng thật, không thay thế.")
    mk.table(doc, ["Lỗi tìm được", "Vòng", "Đã sửa"], [
        ["Module 1, 2 ở chế độ Blind vẫn vẽ toàn lịch sử với z toàn lịch sử", "theo vai (US1)", "dừng ở tháng đang xem, chuẩn hóa đóng băng"],
        ["Module 3 ở chế độ Blind hiện mọi điểm đến 2024 và ghi pha của tháng đang xem", "theo vai (US2)", "dừng ở tháng hiện tại; pha chưa biết là \"Chưa biết kết quả\""],
        ["Nhiệm vụ thật hiện ra trước khi nhập mã người tham gia", "theo nhiệm vụ", "chưa có mã thì không hiện ca nào"],
        ["Thanh bên ghi tên một nước khi ca đang ẩn tên", "theo nhiệm vụ", "ẩn điều khiển thanh bên khi làm nhiệm vụ"],
        ["Không có bài luyện tập cố định", "theo nhiệm vụ", "mã P0 mở bài luyện tập, không vào kết quả"],
    ], [7, 3, 6], font_pt=9)
    mk.caption(doc, "Bảng 8.5. Lỗi tìm được trước khi có người dùng (mỗi lỗi có test)")
    H2("8.6. Mini user study (3 người, định tính)")
    P("Thiết kế within-subjects rút gọn từ sơ đồ 2 × 2: ba người P1, P3, P5 (hai người bắt đầu bằng CRISIS ATLAS, một người bắt đầu bằng baseline; "
      "mỗi tổ hợp giao diện × bộ ca có ít nhất một người). Hai giao diện dùng cùng biến, cùng giai đoạn, cùng quy tắc che tương lai. Hai loại nhiệm "
      "vụ: US2 (phán đoán kiểu Blind Replay, ẩn tên nước và năm, có ca thật và báo động giả) và US1 (\"trong tháng X, theo kênh Y, 3 nước nào chịu "
      "ngoại lực hiệu dụng lớn nhất?\"). Có bài luyện tập cố định (mã P0) và tờ hướng dẫn có bảng giải thích từ (user_study/materials/). Với 3 người "
      "chỉ mô tả và trích ý kiến, không kiểm định.")
    if study_log is None:
        todo(doc, "chưa có nhật ký trong user_study/responses/: điền kết quả 3 người (trang 11 tự tính).")
    else:
        P("Theo người điều phối, cả ba người tham gia đều không chuyên về kinh tế vĩ mô hay tài chính, khác với hai vai của user story; kết quả "
          "nói về mức người không chuyên đọc được giao diện. P1 lệch quy trình (làm US2 ở cả hai giao diện rồi mới làm US1); US1 được chấm lại từ "
          "file đáp án vì máy chạy buổi của P1 thiếu file này. Chi tiết: docs/ket_qua_user_study.md.")
        summ = study_mod.summarize_responses(study_log)
        mk.table(doc, list(summ.columns), [[str(x).replace(".", ",") for x in row] for row in summ.itertuples(index=False)], font_pt=9)
        mk.caption(doc, "Bảng 8.6a. Kết quả mini user study, mô tả (nguồn: user_study/responses/*.csv, cùng hàm với trang 11)")
        by_set = u2.groupby(["set", "interface"]).correct.agg(["sum", "size"])
        rows = [[s] + [f"{_num(by_set.loc[(s, i), 'sum'] / by_set.loc[(s, i), 'size'], 2)} ({int(by_set.loc[(s, i), 'sum'])}/{int(by_set.loc[(s, i), 'size'])})"
                       if (s, i) in by_set.index else "—" for i in ("atlas", "baseline")] for s in ("S1", "S2")]
        mk.table(doc, ["Bộ câu hỏi", "CRISIS ATLAS", "Baseline"], rows, [4, 6, 6], font_pt=9)
        mk.caption(doc, "Bảng 8.6b. US2, tỷ lệ đúng tách theo bộ câu hỏi (với 3 người, ATLAS gặp bộ S2 hai lần)")
        P("Bộ S2 khó hơn hẳn bộ S1 ở cả hai giao diện, nên phần lớn chênh lệch US2 giữa hai giao diện đến từ việc ATLAS gặp bộ S2 nhiều hơn; "
          "nhưng trong từng bộ, baseline vẫn bằng hoặc cao hơn. Ca C3 (Chile 2/2007) có nhãn đến từ đợt Chile 8/2007 do ngân hàng rút tiền gửi "
          "đô la (mục 3.4), nên bỏ sót ở ca này hợp lý về kinh tế.")
        P("**Phát hiện định tính** (người điều phối tổng hợp):")
        mk.bullets(doc, [
            "US1 dễ ở cả hai giao diện: chỉ cần nhìn ô nào đỏ hoặc cao nhất; ATLAS nhanh và chính xác hơn vì đọc một cột tô sáng và bản đồ dễ "
            "hơn dò 12 đường chồng nhau.",
            "US2 khó hơn hẳn: trang baseline có quá nhiều chỉ số và người tham gia không biết các chỉ số đó là gì.",
            "Giai đoạn tương tự không giúp: các nước \"gần nhau\" không liên quan đến nhau; cả 5 giai đoạn gần nhất đều \"không\" mà nước đó vẫn "
            "khủng hoảng. Người tham gia tự nhận ra đúng kết quả chính của đồ án: căn cứ lịch sử yếu.",
            "Bản đồ trạng thái (PCA) khó nhìn, ít thông tin; khớp với việc bản chiếu 2D chỉ giữ khoảng một phần ba phương sai.",
            "Nên ghi rõ trên biểu đồ chuỗi thời gian chỉ số nào tăng là hại, giảm là lợi.",
            "Có những cú sốc lớn ập đến khi các đường chưa có dấu hiệu tăng đáng kể: trạng thái của một nền kinh tế có thể đổi rất nhanh "
            "(khớp với làn sóng 2020 ở Module 4).",
        ])
        P("**Kết luận của study:** giao diện đáp ứng tốt việc đọc ra nước chịu ngoại lực lớn nhất (US1) kể cả với người không chuyên; với việc "
          "phán đoán bất ổn (US2), ATLAS không giúp người không chuyên, dù họ đọc đúng thông điệp rằng căn cứ lịch sử yếu.")
        P("**Thay đổi sau study** (theo góp ý của người tham gia, làm sau khi đã chạy xong cả ba người nên không ảnh hưởng kết quả trên): "
          "mỗi biểu đồ chuỗi thời gian ở trang Baseline và tab Chuỗi thời gian của Blind Replay có nhãn chiều \"↑ xấu\" / \"↓ xấu\" / \"tùy nước\" "
          "trên tiêu đề, và cả hai trang có bảng \"Các chỉ số nghĩa là gì?\" giải thích từng chỉ số bằng lời thường. Hai giao diện dùng chung một "
          "bảng (viz/plain.py) để vẫn công bằng. Chưa làm: chế độ đọc nhanh cho người không chuyên, và câu cảnh báo khi căn cứ của giai đoạn tương "
          "tự yếu. Thay đổi này chưa được kiểm chứng lại với người dùng.")

    # ================================================================== chương 9
    H1("Chương 9. Thảo luận, giới hạn và kết luận")
    H2("9.1. Kiểm soát sai lệch")
    mk.table(doc, ["Bẫy", "Xử lý"], [
        ["Blind Replay ngầm chứa tương lai", "Fit đến 2005 rồi đóng băng; che nhãn, sự kiện, láng giềng chưa đủ thời gian quan sát; Module 1, 2, 3, 5 dừng ở tháng đang xem"],
        ["Thiên kiến nhìn lại", "Vẽ cả báo động giả; Blind Replay; đánh giá theo vai đứng ở tháng ra quyết định"],
        ["Chọn ca có lợi khi minh họa", "Hai tháng của kịch bản theo vai đặt trước theo câu chuyện Fed; US2 xem đúng danh sách của US1; quy tắc cảnh báo đặt trước"],
        ["Các nước cùng tháng dính nhau", "Loại láng giềng cùng nước ±12 tháng và cùng làn sóng"],
        ["Nhãn và đặc trưng trùng nhau", "Bỏ tỷ giá và dự trữ theo tháng để kiểm tra độ nhạy (Bảng 7.5)"],
        ["Đổi ngưỡng để đủ sự kiện", "3σ chính, 2σ chỉ để độ nhạy, định nghĩa từ đầu"],
        ["\"Đông điểm\" bị hiểu là \"nguy hiểm\"", "Neighborhood Lift so với tỷ lệ nền, không dùng mật độ thô"],
        ["PCA bóp méo khoảng cách", "Báo cáo phương sai giữ lại và độ tin cậy; Lift trên không gian gốc"],
    ], [6, 10])
    mk.caption(doc, "Bảng 9.1. Các bẫy và cách xử lý")
    H2("9.2. Giới hạn")
    mk.bullets(doc, [
        f"**Ít đợt độc lập, dồn cục theo làn sóng:** {n3} đợt 3σ, trong đó 6 ở 1997 và 7 ở 2008; {int(cnt.get('none', 0))} đợt nằm ngoài mọi làn sóng đã định nghĩa.",
        "**Đồng biến động, không nhân quả;** ma trận kênh truyền dẫn là giả thuyết cơ chế.",
        "**Căn cứ yếu trên toàn mẫu:** AUC mô tả của Lift gần 0,5; ở chế độ blind không khoảng bootstrap nào tách khỏi 0. Lift cao đáng xem kỹ, Lift "
        "thấp không có nghĩa là an toàn (Thổ Nhĩ Kỳ 2/2018).",
        "**Không có dữ liệu theo phiên bản công bố:** Blind Replay là giả thời gian thực; độ trễ công bố là ước lượng thận trọng.",
        "**Module 4 chưa có chế độ đứng ở một tháng:** nó vẽ mọi làn sóng 1995–2024, người dùng phải tự bỏ qua các làn sóng sau tháng đang xem.",
        "**Ngưỡng EMP tính riêng từng nước** (Ấn Độ thấp, Indonesia cao); chưa chạy ngưỡng gộp làm độ nhạy.",
        "**EMP không có thành phần lãi suất** (dạng hai thành phần của Kaminsky, Lizondo và Reinhart 1998); thêm lãi suất là một phép kiểm độ nhạy chưa chạy.",
        "**Thành phần dự trữ phản ứng với biến động không do thị trường:** Chile 8/2007 do ngân hàng thương mại rút tiền gửi đô la tại ngân hàng trung "
        "ương; dự trữ tính bằng USD còn đổi theo tỷ giá của phần không phải USD. 7/32 đợt 3σ có phần dự trữ lớn hơn phần tỷ giá lúc khởi phát.",
        "**Đối chiếu nhãn với Laeven và Valencia 2018 chỉ ở mức mô tả** (theo năm, đến 2017).",
        "**Baseline chưa mạnh nhất có thể:** ATLAS dùng lịch sử của các nước khác, baseline thì không.",
        "**Proxy nợ ngắn hạn yếu ở Argentina, Thái Lan và Nam Phi;** lực Fed là lãi suất ngắn hạn nên không thấy cú sốc 2013; chưa có nhãn phụ theo mất "
        "giá cộng dồn 12 tháng.",
        "**Mini user study chỉ 3 người,** định tính.",
        "**Các hướng trên được cân nhắc và cố ý để lại** (quyết định ngày 6/12/2026): làm lúc này nghĩa là đổi định nghĩa hoặc kết quả sau khi đã xem số liệu.",
    ])
    H2("9.3. Kết luận và hướng phát triển")
    P(f"**Với giám đốc rủi ro (US1),** app trả lời đủ câu hỏi nhận diện: lực nào đang tích tụ, nước nào hứng nặng nhất, qua kênh nào, mà không dùng "
      f"tương lai. Ở {mon(now)}, danh sách theo dõi chứa đủ ba nước bị áp lực sau đó; ở {mon(contrast)}, nó bỏ sót Chile. Quyết định giảm tỷ trọng vẫn "
      "cần dữ liệu của quỹ và đánh giá trong nước.")
    P("**Với chuyên viên (US2),** app cho so sánh trạng thái hiện tại với các giai đoạn lịch sử đã biết kết cục và xuất ghi chú bằng chứng; nhưng căn "
      "cứ trên toàn mẫu yếu, nên báo cáo cảnh báo phải nêu rõ giới hạn. Ở 2018, bằng chứng lịch sử bắt đúng Argentina và không đủ cho Thổ Nhĩ Kỳ.")
    P("Ngoại lực không đập đều: cùng một cú sốc, nước phơi nhiễm cao hứng nhiều hơn, nhưng lực lớn không tự kéo theo đổ vỡ. App thu hẹp nơi cần nhìn "
      "và cho thấy căn cứ tới đâu; nó không thay người ra quyết định.")
    if study_log is not None:
        P(f"Mini user study (3 người không chuyên) cho kết quả cùng chiều: ATLAS giúp đọc ra nước chịu ngoại lực lớn nhất nhanh và đúng hơn "
          f"({_num(us1_s['atlas'], 2)} so với {_num(us1_s['baseline'], 2)} nước đúng trên 3), nhưng không giúp phán đoán bất ổn; người tham gia tự "
          "thấy căn cứ lịch sử yếu và khủng hoảng có thể ập đến không báo trước.")
    else:
        todo(doc, "thêm 1–2 câu về kết quả mini user study.")
    P("Hướng tiếp theo: dự báo ngoài mẫu với dữ liệu theo phiên bản công bố; chế độ đứng ở một tháng cho Module 4; một baseline mạnh hơn cho phép xem "
      "chuỗi của các nước khác (ẩn danh) đến tháng đang khóa.")

    # ================================================================== tài liệu tham khảo, phụ lục
    H1("Tài liệu tham khảo")
    for ref in REFERENCES:
        mk.para(doc, ref, style="List Number")
    H1("Phụ lục")
    H2("A. Từ điển dữ liệu")
    P("Bảng 3.1 là danh mục biến; nguồn, ngày tải và phiên bản các file tải tay ở docs/ra_soat_nguon.md mục 2 và docs/02_Nhat_ky_du_lieu.docx.")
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
    P("Quy trình: user_study/protocol_us1_us2.md. Tờ hướng dẫn cho người tham gia và danh sách việc của người điều phối: user_study/materials/. "
      "Phiếu đồng ý: docs/03_User_study.docx.")
    H2("D. Đối chiếu rubric")
    mk.table(doc, ["Mục rubric", "Nội dung", "Ở đâu trong báo cáo"], [
        ["1.1", "Bối cảnh; phân loại dữ liệu; quy trình", "Chương 1; mục 3.1; mục 3.2"],
        ["1.2", "02 user story cho 02 vai trò", "Mục 4.1"],
        ["1.3", "Chọn nhóm biểu đồ; wireframe; tiền chú ý và Gestalt", "Mục 4.3; 4.4; 5.3"],
        ["2.1", "Màu HSL, trắng đen, mù màu; dữ liệu-mực, sửa lỗi thiết kế", "Mục 5.4; 5.5"],
        ["2.2", "Phân phối; bất định và khoảng tin cậy", "Mục 6.3; 6.4, 7.3"],
        ["2.3", "Dữ liệu thiếu; chuỗi thời gian; dữ liệu không gian; đáp ứng user story", "Mục 3.5; 6.1; 6.2; chương 8"],
    ], [2.5, 7.5, 6])
    mk.caption(doc, "Bảng D. Mục rubric và vị trí trong báo cáo (chi tiết trang app và ảnh: docs/rubric_mapping.md)")
    doc.save(path)


REFERENCES = [
    "Araújo, T., & Louçã, F. (2007). The geometry of crashes: A measure of the dynamics of stock market crises. *Quantitative Finance*, 7(1), "
    "63–74. https://doi.org/10.1080/14697680601019530",
    "Boonman, T. M., Jacobs, J. P. A. M., Kuper, G. H., & Romero, A. (2019). Early warning systems for currency crises with real-time data. "
    "*Open Economies Review*, 30(4), 813–835. https://doi.org/10.1007/s11079-019-09530-0",
    "Bussière, M., & Fratzscher, M. (2006). Towards a new early warning system of financial crises. *Journal of International Money and "
    "Finance*, 25(6), 953–973.",
    "Caldara, D., & Iacoviello, M. (2022). Measuring geopolitical risk. *American Economic Review*, 112(4), 1194–1225.",
    "Eichengreen, B., Rose, A. K., & Wyplosz, C. (1996). Contagious currency crises. NBER Working Paper 5681.",
    "Göbel, M., & Araújo, T. (2020). Indicators of economic crises: A data-driven clustering approach. *Applied Network Science*, 5. "
    "https://doi.org/10.1007/s41109-020-00280-4",
    "Kaminsky, G., Lizondo, S., & Reinhart, C. M. (1998). Leading indicators of currency crises. *IMF Staff Papers*, 45(1), 1–48.",
    "Laeven, L., & Valencia, F. (2018). Systemic banking crises revisited. IMF Working Paper 18/206.",
    "Laeven, L., & Valencia, F. (2026). Systemic banking crises database: 1970–2025. IMF Working Paper 2026/094. "
    "https://doi.org/10.5089/9798229045971.001",
    "Munzner, T. (2014). *Visualization Analysis and Design*. CRC Press.",
    "Ostrensky, V. P., & da Frota, L. M. (2023). Early warning systems via machine learning: A study of currency crises. *Economia Aplicada*, "
    "27(3), 407–423. https://doi.org/10.11606/1980-5330/ea189768",
    "Rey, H. (2015). Dilemma not trilemma: The global financial cycle and monetary policy independence. NBER Working Paper 21162.",
    "Sarlin, P., & Peltonen, T. A. (2013). Mapping the state of financial stability. *Journal of International Financial Markets, "
    "Institutions and Money*, 26, 46–76.",
]


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="ghi đè file v3 đã có (mất phần đã sửa tay trong v3)")
    ap.add_argument("--out", type=Path, default=OUT, help="đường dẫn file ra (mặc định docs/01_Bao_cao_do_an_v3.docx)")
    args = ap.parse_args()
    if args.out.exists() and not args.force:
        sys.exit(f"bỏ qua: {args.out} đã có. Dùng --force nếu chắc chắn muốn ghi đè (mất phần sửa tay).")
    build(args.out)
    print(f"đã tạo: {args.out}")


if __name__ == "__main__":
    main()
