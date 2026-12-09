"""Sinh deck slide CRISIS ATLAS (định dạng Slides type) từ dữ liệu của repo, theo khung v3 (docs/khung_v3_slide_bao_cao.md).
Chạy từ thư mục repo:
    uv run python scripts/make_slide_deck.py <thư mục ra>   (ví dụ một thư mục tạm; không ghi vào repo)
Mọi con số trên slide được tính ở đây từ data/ và reports/ (và các hàm đã có test); lời thoại nằm trong ghi chú của từng slide.
Ảnh lấy từ reports/figures, đã tải lên deck; BLOBS ghi đường dẫn của chúng trong deck.
"""
from __future__ import annotations

import json
import re
import sys
from html import escape
from pathlib import Path

import numpy as np
import pandas as pd

from crisis_atlas.analysis import fingerprint as fp
from crisis_atlas.analysis import replay as rp
from crisis_atlas.analysis.role_scenarios import us1_scenario, us1_watchlist, us2_scenario
from crisis_atlas.config import PROCESSED_DIR, RAW_DIR, ROOT, settings
from crisis_atlas.viz import data, stories

MIDTERM = "--midterm" in sys.argv[1:]  # deck giữa kỳ (rubric 1.1–1.3), là artifact riêng
OUT = Path(next(a for a in sys.argv[1:] if not a.startswith("--")))
SL = OUT / "project" / "slides"
SL.mkdir(parents=True, exist_ok=True)

INK, PAPER, PAPER2, NIGHT, CREAM = "#17202A", "#F6F4EF", "#ECE8DF", "#13202E", "#F2EEE4"
MUTED, MUTED_D, BLUE, BLUE_D, ORANGE, GHOST = "#4B5563", "#B9C6D3", "#0B5FA5", "#7DB8EE", "#B4531A", "#A7B0BA"
NAMES = {"ARG": "Argentina", "BRA": "Brazil", "CHL": "Chile", "IDN": "Indonesia", "IND": "Ấn Độ", "KOR": "Hàn Quốc",
         "MEX": "Mexico", "MYS": "Malaysia", "PHL": "Philippines", "THA": "Thái Lan", "TUR": "Thổ Nhĩ Kỳ", "ZAF": "Nam Phi"}
# ảnh trong deck (tải từ reports/figures ngày 2026-12-09); mỗi deck là một artifact nên có đường dẫn ảnh riêng
BLOBS_FINAL = {"wire_us1": "/_blob/e2eabf19ce49c8649367d75df375c4b8", "wire_us2": "/_blob/e77b0e95d5a96b90aa2552f7818f94b4",
               "palette": "/_blob/442bced1b698f09652da87bf11205fd2", "coverage": "/_blob/dcfb55c79aa567e1dc41afd9c81daee6"}
BLOBS_MID = {"wire_us1": "/_blob/0f2f649d3d452348e82d65af0f26b960", "wire_us2": "/_blob/959a084578fa7be1c4e8269bb544e4d8",
             "color_intensity": "/_blob/2d00860af8be9473bcc2d6a5f8ed2e2f", "outline_figure_ground": "/_blob/314df93bb2e32c3682fbc6f88f0a269e",
             "shape_similarity": "/_blob/5ea7b66ebb035fea0cb10381a507e4f3", "proximity": "/_blob/f8847c77b4e523f4cd30241afbddfbd0",
             "enclosure": "/_blob/12ab2fb4d66324b63c3cce3d620d46c2", "continuity": "/_blob/322ea9691b9877e3ed4734e47edbb98c",
             "m1_spectrum": "/_blob/5aa91c075c595faed22d4a6cb52caa81", "m2_fed": "/_blob/b7af04d10b39f234aa1e0eeb52ad9eb8",
             "m2_vix": "/_blob/06fdfb6808ef8ece623cda7a0646af9c", "map_2008": "/_blob/1a1d0a14070d68bb75d973463ced9eba",
             "m3_state": "/_blob/037f0b0c2fa6915a3c3fbb96e9908f92", "m3_liftk": "/_blob/1da4c24cfec6c9f6d619a6dbecf83b3a",
             "m4_severity": "/_blob/677886c9f404ad7a48199b5afa8c6f77", "m5_series": "/_blob/51e4701733ac08560f232d1f43938284",
             "palette": "", "coverage": ""}
BLOBS = BLOBS_MID if MIDTERM else BLOBS_FINAL
NOW, CONTRAST = settings()["us1_watch"]["scenario_months"]  # 2018-02 (chính), 2022-03 (đối chiếu)


def vn(x, d=2, sign=False):
    s = f"{x:+.{d}f}" if sign else f"{x:.{d}f}"
    return s.replace(".", ",").replace("-", "−")


def mon(m):  # "2018-02" -> "2/2018"
    y, mm = m.split("-")
    return f"{int(mm)}/{y}"


def write(sid, html):
    (SL / f"{sid}.html").write_text(html.strip() + "\n", encoding="utf-8")


def notes(text):
    return f"<aside>{escape(text)}</aside>"


def plain(md):
    return md.replace("**", "")


# ------------------------------------------------------------------ dữ liệu
panel = pd.read_csv(PROCESSED_DIR / "panel.csv", parse_dates=["date"])
core = data.core_countries()
fs = pd.read_csv(PROCESSED_DIR / "force_spectrum.csv", parse_dates=["date"]).set_index("date")
ff = pd.read_csv(RAW_DIR / "fed_funds.csv", parse_dates=["date"]).set_index("date")["value"]
eps = pd.read_csv(ROOT / "reports/emp_episodes.csv", parse_dates=["onset", "end", "peak_month"])
eps = eps[eps.country.isin(core)]
onsets = {(r.country, r.onset.strftime("%Y-%m"), r.k) for r in eps.itertuples()}
zfed, _, _ = data.exposure_matrix(panel, "fed_rate")
zvix, _, _ = data.exposure_matrix(panel, "risk_aversion")
pc = panel[panel.country.isin(core)]
n3 = len(data.load_episodes(3.0))
rd = rp.load_replay_data()
s1 = {m: us1_scenario(m) for m in (NOW, CONTRAST)}
s2 = {m: us2_scenario(m, rd) for m in (NOW, CONTRAST)}
assert set(s1[NOW]["hit3"]) == {"TUR", "ARG"} and s2[NOW]["hit"] == ["ARG"] and s2[NOW]["missed"] == ["TUR"]
assert s1[CONTRAST]["missed3"] == [("CHL", "2022-06")]


def window_mean(z, a, b):
    return z.loc[:, a:b].mean(axis=1)


def debt(a, b):
    return pc[(pc.date >= a) & (pc.date <= b)].groupby("country").st_ext_debt_to_reserves.mean()


# ------------------------------------------------------------------ deck.json, deck.css
# Các slide từng là dự phòng (labels, fed-exposure, fed-contrast, who, map, fingerprint) đã nhập vào luồng chính 2026-12-09.
ORDER = ["cover", "quiz", "roles", "data", "labels", "design", "fed-force", "us1-who", "fed-exposure", "fed-contrast", "who",
         "map", "us2-analogs", "outcome", "evidence", "fingerprint", "craft", "evaluation", "limits", "end"]
deck = {
    "v": 5, "createdOnFiles": {"v": 1, "at": "2026-12-06T14:44:34Z"}, "lists": "css",
    "format": {"v": 1, "shared": ["project/deck.css"]},
    "title": "CRISIS ATLAS · Slide bảo vệ",
    "order": ORDER,
    "sections": {
        "s1": {"description": "Mở đầu: câu đố Thổ Nhĩ Kỳ 2/2018 và hai người dùng", "start": "cover"},
        "s2": {"description": "Dữ liệu, nhãn EMP đối chiếu L&V, chống rò rỉ tương lai và thiết kế năm module", "start": "data"},
        "s3": {"description": "Vai 1, giám đốc rủi ro: lực Fed nhỏ nhưng đè lệch; 2/2018, cả giai đoạn, 2022 và VIX 2008", "start": "fed-force"},
        "s4": {"description": "Vai 2, chuyên viên: bản đồ trạng thái, lịch sử nói gì, rồi ghép hai vai", "start": "map"},
        "s5": {"description": "Căn cứ trên toàn mẫu, bốn làn sóng, thiết kế để đọc đúng, đánh giá, giới hạn, kết", "start": "evidence"},
    },
    "cover": "cover",
    "faces": {
        "be-vietnam-pro": {"family": "Be Vietnam Pro",
                           "href": "https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;600;700&display=swap"},
        "inter": {"family": "Inter", "href": "https://fonts.googleapis.com/css2?family=Inter:wght@400;600&display=swap"},
    },
    "designSystems": [],
}
(OUT / "project").mkdir(parents=True, exist_ok=True)
(OUT / "project/deck.json").write_text(json.dumps(deck, ensure_ascii=False, indent=1), encoding="utf-8")
css = f"""
:root {{ --ink:{INK}; --paper:{PAPER}; --paper2:{PAPER2}; --night:{NIGHT}; --cream:{CREAM}; --muted:{MUTED};
  --muted-d:{MUTED_D}; --blue:{BLUE}; --blue-d:{BLUE_D}; --orange:{ORANGE}; --ghost:{GHOST}; }}
body {{ font-family:'Inter', Arial, sans-serif; color:var(--ink); }}
section {{ padding:128px 128px 160px; background:var(--paper); display:flex; flex-direction:column; gap:32px;
  counter-increment:page; }}
section.alt {{ background:var(--paper2); }}
section.dark {{ background:var(--night); color:var(--cream); }}
h1, h2, h3 {{ font-family:'Be Vietnam Pro', Georgia, serif; margin:0; }}
h1 {{ font-size:88px; font-weight:700; line-height:1.05; }}
h2 {{ font-size:56px; font-weight:700; line-height:1.1; color:var(--ink); }}
section.dark h2 {{ color:var(--cream); }}
h3 {{ font-size:36px; font-weight:600; line-height:1.2; }}
p {{ margin:0; font-size:28px; line-height:1.4; color:var(--muted); }}
section.dark p {{ color:var(--muted-d); }}
.eyebrow {{ font-size:24px; font-weight:600; letter-spacing:2px; text-transform:uppercase; color:var(--blue); }}
section.dark .eyebrow {{ color:var(--blue-d); }}
.lead {{ font-size:36px; line-height:1.35; color:var(--ink); }}
section.dark .lead {{ color:var(--cream); }}
.small {{ font-size:24px; }}
.foot {{ position:absolute; left:128px; bottom:64px; width:1664px; font-size:24px; color:var(--muted); }}
section.dark .foot {{ color:var(--muted-d); }}
.row {{ display:flex; gap:48px; }}
.col {{ display:flex; flex-direction:column; gap:24px; }}
.grow {{ flex:1; }}
.big {{ font-family:'Be Vietnam Pro', Georgia, serif; font-size:88px; font-weight:700; line-height:1; color:var(--ink); }}
section.dark .big {{ color:var(--cream); }}
.big.blue {{ color:var(--blue); }}
.big.orange {{ color:var(--orange); }}
.stat {{ display:flex; flex-direction:column; gap:12px; }}
.card {{ background:var(--paper2); border-radius:16px; padding:28px 32px; display:flex; flex-direction:column; gap:12px; }}
section.alt .card {{ background:var(--paper); }}
section.dark .card {{ background:#1E2E40; }}
.card h3 {{ font-size:32px; }}
.card .small {{ color:var(--muted); }}
section.dark .card .small {{ color:var(--muted-d); }}
.bars {{ display:flex; flex-direction:column; gap:10px; }}
.bar-row {{ display:grid; grid-template-columns:260px 1fr 330px; gap:20px; align-items:center; }}
.bars.narrow {{ gap:8px; }}
.bars.narrow .bar-row {{ grid-template-columns:200px 1fr 250px; }}
.bar-row p {{ font-size:26px; }}
.bar-row .name {{ color:var(--ink); }}
.track {{ height:30px; background:var(--paper2); border-radius:4px; overflow:hidden; display:flex; }}
section.alt .track {{ background:var(--paper); }}
.fill {{ height:30px; background:var(--ghost); }}
.fill.hot {{ background:var(--orange); }}
.tag {{ font-size:24px; color:var(--muted); }}
.tag.hot {{ color:var(--orange); font-weight:600; }}
.chart {{ position:relative; }}
.chart p {{ position:absolute; font-size:24px; }}
table {{ font-size:26px; color:var(--ink); width:100%; }}
table.mini {{ font-size:24px; }}
.quote {{ font-family:'Be Vietnam Pro', Georgia, serif; font-size:56px; font-weight:600; line-height:1.2; color:var(--cream); }}
.todo {{ color:var(--orange); font-weight:600; }}
.hot {{ color:var(--orange); font-weight:600; }}
.step {{ background:var(--paper2); border-radius:16px; padding:24px 24px; display:flex; flex-direction:column; gap:8px; flex:1; }}
section.alt .step {{ background:var(--paper); }}
.step .num {{ font-family:'Be Vietnam Pro', Georgia, serif; font-size:44px; font-weight:700; color:var(--blue); line-height:1; }}
.step h3 {{ font-size:28px; }}
.step .small {{ color:var(--muted); }}
.shot {{ background:#FFFFFF; border-radius:12px; object-fit:contain; }}
.reveal {{ animation:rise 600ms ease-out both; }}
@keyframes rise {{ from {{ opacity:0; transform:translateY(24px); }} to {{ opacity:1; transform:translateY(0); }} }}
"""
(OUT / "project/deck.css").write_text(css.strip() + "\n", encoding="utf-8")

# ================================================================== 1 cover
write("cover", f"""
<section id="cover" class="dark" data-transition="fade" style="justify-content:center;">
<p class="eyebrow">Đồ án môn Trực quan hóa dữ liệu</p>
<h1>CRISIS ATLAS</h1>
<p class="lead">Ngoại lực toàn cầu và hành trình của 12 nền kinh tế mới nổi trước các đợt áp lực ngoại hối, 1995–2024</p>
<p>[Họ và tên] · [Mã sinh viên] · GVHD: [Tên giảng viên] · [Ngày bảo vệ]</p>
{notes("Chào hội đồng. Đi thẳng vào câu đố, không giới thiệu dài.")}
</section>""")

# ================================================================== 2 quiz
write("quiz", f"""
<section id="quiz" class="dark" data-transition="fade" style="justify-content:center; gap:40px;">
<p class="eyebrow">Câu đố · Blind Replay</p>
<p class="quote">Bạn đứng ở tháng {mon(NOW)}. Mọi dữ liệu sau tháng này đã bị che.</p>
<p class="lead">Trong 12 tháng tới, Thổ Nhĩ Kỳ có chịu áp lực ngoại hối nghiêm trọng (EMP vượt ngưỡng 3σ) không?</p>
<p>Chuyển sang app, trang Blind Replay: Thổ Nhĩ Kỳ, tháng {NOW}, đặt sẵn (nút “Ca mở màn”). Hỏi hội đồng đoán và mức tự tin. Chưa bấm mở kết quả.</p>
{notes(f"Thời lượng 45 giây. Lời thoại: Trước khi tôi giải thích gì, mời thầy cô thử. Đây là Thổ Nhĩ Kỳ, tháng {mon(NOW)}, mọi dữ liệu sau tháng này đã bị che. Trong 12 tháng tới nước này có chịu áp lực ngoại hối nghiêm trọng không? (đợi hội đồng trả lời, hỏi mức tự tin) Tôi chưa mở đáp án; ta sẽ quay lại ca này sau khi đi qua cách hai người dùng của đồ án làm việc.")}
</section>""")

# ================================================================== 3 roles
us = stories.USER_STORIES
rs = stories.ROLE_SCENARIOS
role_cards = "\n".join(
    f'<div class="card grow"><p class="eyebrow">{sid} · {us[sid]["level"]}</p><h3>{us[sid]["role"].capitalize()}</h3>'
    f'<p class="small">“{us[sid]["text"]}”</p><p class="small"><b>Việc cần làm:</b> {plain(rs[sid]["job"])}</p></div>'
    for sid in ("US1", "US2"))
write("roles", f"""
<section id="roles" data-transition="fade">
<p class="eyebrow">Hai người dùng</p>
<h2>Một người chọn nước cần xem, một người viết cảnh báo có căn cứ</h2>
<div class="row" style="gap:32px; align-items:stretch;">
{role_cards}
</div>
<p class="foot">Đồ án chỉ mô tả, không dự báo. Mức đáp ứng của mỗi vai được chấm trên trang 11 “Đáp ứng User Stories”.</p>
{notes("Thời lượng 45 giây. Lời thoại: Đồ án phục vụ hai người dùng. Giám đốc rủi ro của một quỹ cần biết ngoại lực nào đang tích tụ và nước nào hứng nặng nhất, để quyết định giảm tỷ trọng trước khi áp lực bùng phát. Chuyên viên phân tích nhận danh sách đó, xem từng nước so với các giai đoạn lịch sử tương tự, rồi viết báo cáo cảnh báo. Cả hai chỉ được dùng những gì đã biết ở tháng ra quyết định. Đây là công cụ mô tả, không dự báo.")}
</section>""")

# ================================================================== 4 data
steps = [("1", "Tải 6 nguồn công khai", "IMF, World Bank, BIS, FRED, GPR, Chinn–Ito; tái lập bằng một script"),
         ("2", "Căn độ trễ công bố", "biến năm chỉ xuất hiện từ tháng được công bố (trễ 12–18 tháng)"),
         ("3", "Nhãn EMP 3σ", "tỷ giá và dự trữ (dạng Kaminsky–Lizondo–Reinhart 1998), ngưỡng riêng từng nước"),
         ("4", "Không gian trạng thái", "PCA và Neighborhood Lift trên không gian gốc"),
         ("5", "App 5 module", "Historical Atlas hoặc Blind Replay")]
step_html = "\n".join(f'<div class="step"><p class="num">{n}</p><h3>{t}</h3><p class="small">{d}</p></div>' for n, t, d in steps)
calib = settings()["period"]["calibration_end"]
write("data", f"""
<section id="data" class="alt" data-transition="fade">
<p class="eyebrow">Dữ liệu</p>
<h2>12 nước × 360 tháng, nhãn EMP 3σ, không dùng dữ liệu tương lai</h2>
<div class="row" style="gap:20px; align-items:stretch;">
{step_html}
</div>
<div class="row" style="gap:64px;">
<div class="stat"><p class="big">12</p><p>nền kinh tế mới nổi</p></div>
<div class="stat"><p class="big">360</p><p>tháng, 1995–2024</p></div>
<div class="stat"><p class="big orange">{n3}</p><p>đợt khởi phát 3σ</p></div>
<div class="stat"><p class="big blue">{calib[:4]}</p><p>chuẩn hóa đóng băng đến {mon(calib)} (Blind Replay)</p></div>
</div>
<p class="foot">Blind Replay: Module 1, 2, 3, 5 dừng ở tháng đang xem, không lộ pha chưa biết. 2σ chỉ để phân tích độ nhạy.</p>
{notes(f"Thời lượng 1 phút. Lời thoại: Dữ liệu là 12 nền kinh tế mới nổi theo tháng từ 1995 đến 2024, lấy từ sáu nguồn công khai và dựng lại được bằng một script. Biến năm chỉ xuất hiện từ tháng nó được công bố. Nhãn là chỉ số áp lực ngoại hối EMP, dạng hai thành phần tỷ giá và dự trữ của Kaminsky, Lizondo và Reinhart 1998, vượt ngưỡng 3σ của chính nước đó: có {n3} đợt khởi phát. Quan trọng nhất cho hai người dùng: ở chế độ Blind Replay, chuẩn hóa đóng băng đến {mon(calib)} và mọi module dừng ở tháng đang xem. Nếu hỏi vì sao không có lãi suất trong EMP: lãi suất thị trường theo tháng ở nước mới nổi thường thiếu hoặc bị điều tiết, nên các nghiên cứu theo hướng KLR bỏ thành phần này.")}
</section>""")

# ================================================================== 5 design
write("design", f"""
<section id="design" data-transition="fade" style="gap:24px;">
<p class="eyebrow">Thiết kế</p>
<h2>Năm module nối nhau theo đúng thứ tự làm việc của hai vai</h2>
<div class="row" style="gap:48px;">
<div class="col" style="gap:12px; width:808px;"><img class="shot" src="{BLOBS['wire_us1']}" alt="Wireframe US1: Module 1, Module 2, bản đồ, đọc từ trên xuống" style="width:808px; height:487px;"><p class="small">US1: lực nào tích tụ (Module 1) → ai hứng, qua kênh nào (Module 2, bản đồ)</p></div>
<div class="col" style="gap:12px; width:808px;"><img class="shot" src="{BLOBS['wire_us2']}" alt="Wireframe US2: chọn nước và tháng, bản đồ trạng thái, giai đoạn tương tự, các làn sóng, phán đoán rồi mở kết quả" style="width:808px; height:470px;"><p class="small">US2: trạng thái so với lịch sử (Module 3) → giai đoạn tương tự (Module 5) → các làn sóng (Module 4)</p></div>
</div>
<p class="foot">Mỗi câu hỏi của người dùng gắn một nhóm biểu đồ (trang 10). Chọn nước hoặc khoảng thời gian ở một module thì các module khác đổi theo.</p>
{notes("Thời lượng 45 giây. Lời thoại: Năm module được sắp theo thứ tự làm việc của hai vai. Giám đốc rủi ro đọc từ Module 1 (lực nào đang tích tụ) xuống Module 2 và bản đồ (ai hứng, qua kênh nào). Chuyên viên đi từ bản đồ trạng thái sang giai đoạn tương tự và các làn sóng, rồi tự phán đoán trước khi mở kết quả. Mỗi câu hỏi gắn một nhóm biểu đồ: heatmap cho chuỗi nhiều nước, bản đồ cho không gian, bảng cho giai đoạn tương tự, small multiples cho các làn sóng.")}
</section>""")

# ================================================================== 6 fed-force (Module 1 line)
z = fs["z_fed"].loc["1995-01":"2024-12"]
W, H = 1664, 380
lo, hi = float(np.nanmin(z.values)) - 0.1, float(np.nanmax(z.values)) + 0.2
xs = np.linspace(0, W, len(z))
ys = H - (z.values - lo) / (hi - lo) * H
segs, cur = [], []
for x, y in zip(xs, ys, strict=True):
    if np.isnan(y):
        if cur:
            segs.append(cur)
        cur = []
    else:
        cur.append(f"{x:.1f} {y:.1f}")
if cur:
    segs.append(cur)
path = " ".join("M" + " L".join(sg) for sg in segs)
idx = {d.strftime("%Y-%m"): i for i, d in enumerate(z.index)}


def band(a, b, color):
    x0, x1 = xs[idx[a]], xs[idx[b]]
    return f'<rect x="{x0:.1f}" y="0" width="{x1 - x0:.1f}" height="{H}" fill="{color}"/>'


y0 = H - (0 - lo) / (hi - lo) * H
svg = (f'<svg aria-label="Thay đổi 12 tháng của lãi suất Fed (z-score), 1995–2024; vùng tô: 6/2017–8/2018 và 3/2022–7/2023" '
       f'width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">'
       + band("2017-06", "2018-08", "#F3D9C8") + band("2022-03", "2023-07", "#F3D9C8")
       + f'<line x1="0" y1="{y0:.1f}" x2="{W}" y2="{y0:.1f}" stroke="#C9CED6" stroke-width="2"/>'
       + f'<path d="{path}" fill="none" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/></svg>')
years = "".join(f'<p style="left:{xs[idx[f"{yr}-01"]] - 30:.0f}px; top:{H + 8}px; width:80px;">{yr}</p>'
                for yr in (1995, 2000, 2005, 2010, 2015, 2020))
z18, z22 = fs.loc["2017-06":"2018-12", "z_fed"].max(), fs.loc["2022-03":"2023-07", "z_fed"].max()
lab = (f'<p style="left:{xs[idx["2017-06"]] - 120:.0f}px; top:{ys[idx["2018-11"]] - 60:.0f}px; width:260px; color:{ORANGE};">2017–18: z {vn(z18)}</p>'
       f'<p style="left:{xs[idx["2022-03"]] - 330:.0f}px; top:10px; width:300px; color:{ORANGE}; text-align:right;">2022–23: z {vn(z22)}</p>')
write("fed-force", f"""
<section id="fed-force" data-transition="fade">
<p class="eyebrow">Vai 1 · Giám đốc rủi ro · Module 1</p>
<h2>Lực nhỏ: Fed chỉ tăng từ {vn(ff['2017-06'].iloc[0])}% lên {vn(ff['2018-08'].iloc[0])}% (z cao nhất {vn(z18)})</h2>
<div class="row">
<div class="stat"><p>6/2017 → 8/2018</p><p class="big orange">{vn(ff['2017-06'].iloc[0])}% → {vn(ff['2018-08'].iloc[0])}%</p></div>
<div class="stat"><p>3/2022 → 7/2023</p><p class="big">{vn(ff['2022-03'].iloc[0])}% → {vn(ff['2023-07'].iloc[0])}%</p></div>
</div>
<div class="chart" style="width:{W}px; height:{H + 44}px;">
{svg}
{years}{lab}
</div>
<p class="foot">Đường: z-score của thay đổi 12 tháng của lãi suất Fed funds (Module 1, toàn lịch sử). Nguồn: FRED; data/processed/force_spectrum.csv.</p>
{notes(f"Thời lượng 45 giây. Lời thoại: Giám đốc rủi ro mở Module 1: năm lực toàn cầu trong 30 năm. Lấy lãi suất Fed. Từ 6/2017 đến 8/2018, Fed chỉ nâng từ {vn(ff['2017-06'].iloc[0])}% lên {vn(ff['2018-08'].iloc[0])}%. Dải này rất nhạt, z cao nhất khoảng {vn(z18)}, trong khi đợt 2022–23 lên tới {vn(z22)}. Một lực nhỏ thì đè lên ai? Đó là câu hỏi của Module 2.")}
</section>""")


# ================================================================== bars helper (dùng cho us1-who, fed-exposure, fed-contrast, who)
def bars(zmean, dmean, tags, scale, default=None, cls="bars"):
    order = zmean.sort_values(ascending=False).index
    rows = []
    for c in order:
        hot = c in tags
        w = max(zmean[c], 0) / scale * 100
        tag = tags.get(c, default(c) if default else f"nợ NH/dự trữ {dmean[c]:.0f}%")
        rows.append(f'<div class="bar-row"><p class="name">{NAMES[c]}</p>'
                    f'<div class="track"><div class="fill{" hot" if hot else ""}" style="width:{w:.1f}%;"></div></div>'
                    f'<p class="tag{" hot" if hot else ""}">{tag}</p></div>')
    return f'<div class="{cls}">' + "\n".join(rows) + "</div>"


# ================================================================== 7 us1-who (đứng ở NOW, Blind Replay)
watch = us1_watchlist(NOW, panel)
watch["code"] = watch["Nước"].str.extract(r"\((\w+)\)$")[0]
fedcol = data.CHANNEL_LABELS["fed_rate"]
fed_now = watch.set_index("code")[fedcol]
top_fed = list(fed_now.sort_values(ascending=False).index[:settings()["us1_watch"]["top"]])
listed = s1[NOW]["listed"]
tags_now = {c: f"z {vn(fed_now[c])}" for c in top_fed}
fed_bars = bars(fed_now, None, tags_now, max(fed_now.max(), 0.01) * 1.05, default=lambda c: f"z {vn(fed_now[c])}",
                cls="bars narrow")
wrow = watch.set_index("code")
list_html = "\n".join(
    f'<p class="small"><b>{n}. {NAMES[c]}</b> · {int(wrow.at[c, "Số kênh trong top 3"])} kênh</p>'
    for n, c in enumerate(listed, start=1))
d_now = debt(pd.Timestamp(NOW + "-01") - pd.DateOffset(months=11), pd.Timestamp(NOW + "-01"))
write("us1-who", f"""
<section id="us1-who" class="alt" data-transition="fade" style="gap:24px;">
<p class="eyebrow">Vai 1 · Module 2 ở chế độ Blind Replay, đứng ở {mon(NOW)}</p>
<h2>Nhưng đè lệch: Argentina và Thổ Nhĩ Kỳ hứng lực Fed nặng nhất</h2>
<div class="row" style="gap:48px; align-items:flex-start;">
<div class="col grow" style="gap:12px;"><p class="small">Kênh Fed × nợ ngắn hạn/dự trữ, áp lực dương TB 12 tháng tới {mon(NOW)}; cam: 3 nước đầu</p>
{fed_bars}</div>
<div class="card" style="width:420px;"><h3>Danh sách theo dõi</h3><p class="small">5 nước nằm trong top 3 ở nhiều kênh nhất, chỉ dùng dữ liệu đến {mon(NOW)}</p>
{list_html}</div>
</div>
<p class="foot">Chuẩn hóa đóng băng đến {mon(calib)}; không dùng tháng nào sau {mon(NOW)}. Nguồn: Module 2, trang 11.</p>
{notes(f"Thời lượng 1 phút. Lời thoại: Giám đốc rủi ro chuyển Module 2 sang chế độ Blind Replay và đứng ở {mon(NOW)}: không có tháng nào sau đó. Ở kênh Fed nhân với nợ ngắn hạn so với dự trữ, lực nhỏ nhưng không chia đều: {', '.join(NAMES[c] for c in top_fed)} đứng đầu. Danh sách theo dõi bên phải gộp cả năm kênh: {', '.join(NAMES[c] for c in listed)}. Hàn Quốc vào danh sách vì rủi ro địa chính trị (căng thẳng Triều Tiên), không phải vì Fed. Nợ ngắn hạn so với dự trữ trung bình 12 tháng tới {mon(NOW)}: Argentina {d_now['ARG']:.0f}%, Thổ Nhĩ Kỳ {d_now['TUR']:.0f}%, Brazil {d_now['BRA']:.0f}%. Đây là đầu ra của vai 1: một danh sách ngắn cần xem kỹ, kèm kênh gây áp lực. Danh sách chưa phải cảnh báo.")}
</section>""")

# ================================================================== 8 us2-analogs (ARG, TUR ở NOW)
thr = settings()["us2_role"]["warn_if_lift_lo_above"]


def analog_col(c):
    i = rp.row_index(rd, c, NOW)
    lf, an = rp.current_lift(rd, i), rp.analog_table(rd, i)
    warn = lf["lo"] > thr
    trs = "".join(
        f"<tr><td>{NAMES[r.country]} {r.date:%Y-%m}</td><td>{'có' if r.outcome == 'có' else 'không'}</td>"
        f"<td>{'' if pd.isna(r.months_to_onset) else f'{int(r.months_to_onset)} th'}</td><td>{vn(r.peak_emp_ratio)}</td></tr>"
        for r in an.itertuples())
    n_yes = int((an.outcome == "có").sum())
    verdict = ('<p class="hot">Kết luận: cảnh báo</p>' if warn
               else '<p style="color:var(--ink); font-weight:600;">Kết luận: không đủ căn cứ cảnh báo</p>')
    return (f'<div class="col" style="gap:14px; width:808px;"><h3>{NAMES[c]} · {mon(NOW)}</h3>'
            f'<p class="big{" orange" if warn else ""}">Lift {vn(lf["lift"])}</p>'
            f'<p class="small">dải qua k: {vn(lf["lo"])}–{vn(lf["hi"])} · tỷ lệ nền π = {vn(lf["pi"], 3)} · '
            f'{n_yes}/{len(an)} giai đoạn tương tự có khủng hoảng</p>{verdict}'
            f'<table class="mini"><tr><th>Giai đoạn tương tự</th><th>Khủng hoảng?</th><th>Sau</th><th>EMP cao nhất</th></tr>{trs}</table></div>')


write("us2-analogs", f"""
<section id="us2-analogs" data-transition="fade" style="gap:24px;">
<p class="eyebrow">Vai 2 · Chuyên viên · Blind Replay, tab “Giai đoạn tương tự”</p>
<h2>Lịch sử của Argentina đáng lo, của Thổ Nhĩ Kỳ thì không</h2>
<div class="row" style="gap:48px; align-items:flex-start;">
{analog_col("ARG")}
{analog_col("TUR")}
</div>
<p class="foot">Quy tắc đặt trước: cảnh báo khi cả dải Lift qua k nằm trên {vn(thr, 0)}. EMP cao nhất: 12 tháng sau giai đoạn đó, 1 = ngưỡng 3σ.</p>
{notes(f"Thời lượng 1 phút. Lời thoại: Chuyên viên nhận danh sách và xem từng nước trong Blind Replay, vẫn đứng ở {mon(NOW)}. Argentina: vùng lân cận trong quá khứ có tỷ lệ tháng tiền khủng hoảng cao gấp khoảng năm lần bình thường, và 2 trong 5 giai đoạn giống nhất đã khủng hoảng sau 2 và 5 tháng. Theo quy tắc đặt trước, đó là cảnh báo. Thổ Nhĩ Kỳ, chính là câu đố lúc đầu: Lift bằng 0, không giai đoạn tương tự nào dẫn tới khủng hoảng, nên chuyên viên không có căn cứ để cảnh báo. Nút Tải ghi chú bằng chứng đưa đúng các con số này vào báo cáo, kèm giới hạn.")}
</section>""")

# ================================================================== 9 outcome (ghép hai vai, hai tháng)
def outcome_short(c, m):
    t = s1[m]["table"]
    v = t.loc[t["Nước"].str.endswith(f"({c})")].iloc[0, -1]
    return v.replace("khởi phát 3σ ", "3σ · ").replace("chỉ vượt 2σ ", "chỉ 2σ · ")


def outcome_table(m):
    t2 = s2[m]["table"]
    rows = []
    for c in s1[m]["listed"]:
        r = t2[t2["Nước"].str.endswith(f"({c})")].iloc[0]
        warn = r["Kết luận của chuyên viên"] == "cảnh báo"
        out = outcome_short(c, m)
        us2_cell = '<b class="hot">cảnh báo</b>' if warn else "không"
        out_cell = f"<b>{out}</b>" if out.startswith("3σ") else out
        n_ch = int(wrow_m[m].at[c, "Số kênh trong top 3"])
        rows.append(f"<tr><td>{NAMES[c]}</td><td>{n_ch}</td><td>{us2_cell}</td><td>{out_cell}</td></tr>")
    return ('<table class="mini"><tr><th>Danh sách US1</th><th>Số kênh</th><th>US2</th><th>12 tháng sau</th></tr>'
            + "".join(rows) + "</table>")


wrow_m = {}
for m in (NOW, CONTRAST):
    w_ = us1_watchlist(m, panel)
    w_["code"] = w_["Nước"].str.extract(r"\((\w+)\)$")[0]
    wrow_m[m] = w_.set_index("code")
miss = ", ".join(f"{NAMES[c]} ({mon(d)})" for c, d in s1[CONTRAST]["missed3"])
write("outcome", f"""
<section id="outcome" class="alt" data-transition="fade" style="gap:24px;">
<p class="eyebrow">Ghép hai vai · cột cuối là đối chiếu, dùng tương lai</p>
<h2>{mon(NOW)} bắt đúng Argentina, sót Thổ Nhĩ Kỳ; {mon(CONTRAST)} danh sách sót Chile</h2>
<div class="row" style="gap:48px; align-items:flex-start;">
<div class="col" style="gap:12px; width:808px;"><h3>Đứng ở {mon(NOW)}</h3>{outcome_table(NOW)}
<p class="small">Danh sách có đủ 3 nước bị áp lực sau đó; chuyên viên giữ lại đúng Argentina nhưng loại Thổ Nhĩ Kỳ.</p></div>
<div class="col" style="gap:12px; width:808px;"><h3>Đứng ở {mon(CONTRAST)}</h3>{outcome_table(CONTRAST)}
<p class="small">Không cảnh báo ai, và không nước nào trong danh sách khủng hoảng 3σ; nhưng {miss} nằm ngoài danh sách.</p></div>
</div>
<p class="foot">Hai tháng chọn theo câu chuyện Fed đã chốt trước. Minh họa mô tả, không phải đánh giá dự báo. Nguồn: trang 11.</p>
{notes(f"Thời lượng 1 phút. Lời thoại: Ghép hai vai lại. Đứng ở {mon(NOW)}: danh sách của giám đốc rủi ro có đủ ba nước bị áp lực sau đó, Thổ Nhĩ Kỳ, Argentina và Nam Phi. Chuyên viên giữ lại đúng Argentina, nhưng loại Thổ Nhĩ Kỳ vì lịch sử của nó không giống các giai đoạn tiền khủng hoảng. Đáp án câu đố: Thổ Nhĩ Kỳ khởi phát tháng 8/2018. Đứng ở {mon(CONTRAST)}, khi Fed tăng mạnh nhất 30 năm: không ai được cảnh báo và không nước nào trong danh sách khủng hoảng 3σ, nhưng Chile, nằm ngoài danh sách, khởi phát tháng 6/2022. Tôi chọn hai tháng này theo câu chuyện Fed đã chốt trước, không sau khi xem kết quả.")}
</section>""")

# ================================================================== 10 evidence (forest)
summ = pd.read_csv(ROOT / "reports/ablation_summary.csv", encoding="utf-8-sig")
main = summ[(summ.label == "3s") & (~summ.strict) & (summ.rule == "onset")]
auc_h = float(main[(main.space == "D") & (main["mode"] == "historical")].iloc[0].auc)
auc_b = float(main[(main.space == "D") & (main["mode"] == "blind")].iloc[0].auc)
b = pd.read_csv(ROOT / "reports/ablation_bootstrap.csv", encoding="utf-8-sig")
b = b[(b.label == "3s") & (~b.strict) & (b.rule == "onset")]
rows = []
for mode in ("historical", "blind"):
    for pair in ("C − B", "D − B", "D − C"):
        for cl in ("ep_cluster", "wave_cluster"):
            r = b[(b["mode"] == mode) & (b.pair == pair) & (b.cluster == cl)]
            if len(r):
                rows.append((mode, pair, cl, r.iloc[0]))
FW, rowh = 1000, 42
FH = rowh * len(rows)
vmin, vmax = -0.8, 1.0


def fx(v):
    return (v - vmin) / (vmax - vmin) * FW


parts = [f'<line x1="{fx(0):.1f}" y1="0" x2="{fx(0):.1f}" y2="{FH}" stroke="{INK}" stroke-width="2" stroke-dasharray="6 6"/>']
for i, (mode, pair, cl, r) in enumerate(rows):
    y = i * rowh + rowh / 2
    col = ORANGE if r.ci_lo > 0 else "#8A94A0"
    parts.append(f'<line x1="{fx(r.ci_lo):.1f}" y1="{y:.1f}" x2="{fx(r.ci_hi):.1f}" y2="{y:.1f}" stroke="{col}" stroke-width="6" stroke-linecap="round"/>')
    parts.append(f'<circle cx="{fx(r.diff_point):.1f}" cy="{y:.1f}" r="11" fill="{col}"/>')
svgf = (f'<svg aria-label="Khoảng bootstrap 95% của chênh lệch Lift giữa các không gian; cam: cận dưới trên 0" width="{FW}" height="{FH}" '
        f'viewBox="0 0 {FW} {FH}" xmlns="http://www.w3.org/2000/svg">' + "".join(parts) + "</svg>")
lab_rows = "".join(
    f'<p style="left:0px; top:{i * rowh + 8}px; width:560px; font-size:24px; color:{INK if mode == "historical" else MUTED};">'
    f'{"Historical" if mode == "historical" else "Blind"} · {pair} · {"cụm đợt" if cl == "ep_cluster" else "cụm làn sóng"}</p>'
    for i, (mode, pair, cl, r) in enumerate(rows))
cb = b[(b["mode"] == "historical") & (b.pair == "C − B") & (b.cluster == "ep_cluster")].iloc[0]
db = b[(b["mode"] == "historical") & (b.pair == "D − B")]
assert len(rows) <= 24
write("evidence", f"""
<section id="evidence" class="alt" data-transition="fade" style="gap:24px;">
<p class="eyebrow">Căn cứ trên toàn mẫu · Neighborhood Lift, 3σ, không gian B / C / D</p>
<h2>Căn cứ yếu: ngoại lực tách hơn chỉ báo nội tại khi dùng toàn lịch sử, blind thì chưa</h2>
<div class="row" style="gap:24px; align-items:flex-start;">
<div class="chart" style="width:560px; height:{FH}px;">{lab_rows}</div>
<div class="col" style="gap:8px;">
{svgf}
<div class="chart" style="width:{FW}px; height:36px;">{"".join(f'<p style="left:{fx(v) - 40:.0f}px; top:0px; width:80px; text-align:center;">{vn(v, 1) if v else "0"}</p>' for v in (-0.5, 0.0, 0.5, 1.0))}</div>
</div>
</div>
<p class="foot">B: nội tại; C: ngoại lực; D: kết hợp. Thanh: khoảng bootstrap 95%, cam: cận dưới trên 0. AUC của D: {vn(auc_h)} / {vn(auc_b)}.</p>
{notes(f"Thời lượng 1 phút. Lời thoại: Hai tháng là minh họa; còn trên toàn mẫu thì sao? Khi dùng toàn lịch sử, Neighborhood Lift cho chênh lệch C − B là {vn(cb.diff_point, 2, True)}, khoảng bootstrap theo cụm đợt từ {vn(cb.ci_lo, 2, True)} đến {vn(cb.ci_hi, 2, True)}. D − B có cận dưới {vn(db[db.cluster == 'ep_cluster'].iloc[0].ci_lo, 4, True)} theo cụm đợt và {vn(db[db.cluster == 'wave_cluster'].iloc[0].ci_lo, 4, True)} theo cụm làn sóng. Nhưng ở chế độ blind, đúng điều kiện của hai người dùng, các khoảng đều chứa 0; AUC mô tả chỉ {vn(auc_h)} và {vn(auc_b)}. Vì vậy tháng tiền khủng hoảng chồng lên tháng bình thường, và Thổ Nhĩ Kỳ 2018 là chuyện bình thường của dữ liệu này, không phải lỗi riêng. App thu hẹp nơi cần nhìn, không phải máy báo động.")}
</section>""")

# ================================================================== 11 craft
write("craft", f"""
<section id="craft" data-transition="fade" style="gap:24px;">
<p class="eyebrow">Thiết kế để đọc đúng</p>
<h2>Màu an toàn với người mù màu, dữ liệu thiếu hiện rõ, bất định luôn đi kèm</h2>
<div class="row" style="gap:52px; align-items:flex-start;">
<div class="col" style="gap:12px; width:520px;"><img class="shot" src="{BLOBS['palette']}" alt="Bảng màu của app dưới mô phỏng các dạng mù màu (Machado 2009) và thang xám" style="width:520px; height:294px;"><h3>Màu</h3><p class="small">Thang xanh dương–cam quanh điểm giữa gần trắng; bốn pha khác độ sáng ít nhất 19,9 L* và có marker riêng.</p></div>
<div class="col" style="gap:12px; width:520px;"><img class="shot" src="{BLOBS['coverage']}" alt="Heatmap độ phủ dữ liệu theo quốc gia, biến và thời gian" style="width:520px; height:325px;"><h3>Dữ liệu thiếu</h3><p class="small">Phân biệt có, thay thế, chưa công bố và thiếu thật; chỉ điền xuôi, không nội suy ngược.</p></div>
<div class="col" style="gap:12px; width:520px;"><div class="card"><h3>Bất định</h3><p class="small">Lift kèm dải qua k; forest plot có khoảng bootstrap; ô ít đợt có cảnh báo.</p></div>
<div class="card"><h3>Dữ liệu-mực</h3><p class="small">Trang Before/After: lỗi, quyết định sửa, lý do.</p></div>
<div class="card"><h3>Lời thường</h3><p class="small">Sau user study: biểu đồ ghi “↑ xấu / ↓ xấu”, kèm bảng giải thích chỉ số.</p></div></div>
</div>
<p class="foot">Kiểm tra màu: scripts/check_palette.py. Độ phủ: trang 8. Before/After: trang 7.</p>
{notes("Thời lượng 30 giây. Lời thoại: Ba quyết định thiết kế để người dùng đọc đúng. Màu: thang xanh dương–cam, kiểm bằng mô phỏng mù màu và in trắng đen; bốn pha khác độ sáng và có marker riêng. Dữ liệu thiếu: hiện rõ ô nào có, ô nào thay thế, ô nào chưa công bố, ô nào thiếu thật, và không nội suy ngược. Bất định: Lift luôn đi kèm dải theo số láng giềng, ô ít đợt có cảnh báo. Và một thay đổi sau user study: người tham gia không biết chỉ số nào tăng là xấu, nên mỗi biểu đồ chuỗi thời gian nay ghi rõ chiều xấu, kèm bảng giải thích bằng lời thường.")}
</section>""")

# ================================================================== 12 evaluation
from crisis_atlas.analysis import study as study_mod

slog = study_mod.load_responses()  # user_study/responses/*.csv (ngoài git); None thì slide để chỗ trống
if slog is not None:
    cset = dict(pd.read_csv(ROOT / "user_study/cases.csv", encoding="utf-8-sig")[["case", "set"]].itertuples(index=False))
    su1 = slog[slog.kind == "US1"].groupby("interface").agg(s=("score", "mean"), t=("seconds", "median"))
    su2 = slog[(slog.kind != "US1") & (slog.kind != "trong đợt")].assign(set=lambda d: d.case.map(cset))
    acc = su2.groupby("interface").correct.mean().astype(float)
    bys = su2.groupby(["set", "interface"]).correct.agg(["sum", "size"])

    def frac(s, i):
        return f"{int(bys.loc[(s, i), 'sum'])}/{int(bys.loc[(s, i), 'size'])}" if (s, i) in bys.index else "—"

    res_rows = (f"<tr><td>US1 · số nước đúng / 3</td><td><b>{vn(su1.s['atlas'])}</b></td><td>{vn(su1.s['baseline'])}</td></tr>"
                f"<tr><td>US1 · thời gian trung vị</td><td><b>{su1.t['atlas']:.0f} giây</b></td><td>{su1.t['baseline']:.0f} giây</td></tr>"
                f"<tr><td>US2 · tỷ lệ đúng</td><td>{vn(acc['atlas'])}</td><td><b>{vn(acc['baseline'])}</b></td></tr>"
                f"<tr><td>US2 · bộ S1 / bộ S2</td><td>{frac('S1', 'atlas')} · {frac('S2', 'atlas')}</td><td>{frac('S1', 'baseline')} · {frac('S2', 'baseline')}</td></tr>")
    n_people = slog.participant.nunique()
    title = "Người dùng đọc ra nước chịu lực lớn nhất nhanh và đúng hơn với ATLAS; phán đoán bất ổn thì không"
    study_note = (f"Thời lượng 1 phút. Lời thoại: Tôi chạy mini user study với {n_people} người không chuyên. Ở nhiệm vụ của giám đốc rủi ro, "
                  f"tìm 3 nước chịu ngoại lực lớn nhất, ATLAS đúng {vn(su1.s['atlas'])} trên 3 so với {vn(su1.s['baseline'])}, và nhanh hơn: người "
                  "dùng chỉ cần nhìn ô đỏ nhất. Ở nhiệm vụ phán đoán bất ổn, ATLAS không giúp người không chuyên: đúng "
                  f"{vn(acc['atlas'])} so với {vn(acc['baseline'])}. Một phần do bộ câu hỏi S2 khó hơn hẳn và ATLAS gặp nó hai lần, nhưng trong từng "
                  "bộ baseline vẫn bằng hoặc cao hơn, nên tôi không nói ATLAS tốt hơn ở đây. Điều đáng chú ý là người dùng tự nói ra đúng kết quả "
                  "của đồ án: các giai đoạn giống nhau không báo trước được, và khủng hoảng có thể ập đến khi chưa thấy dấu hiệu. Họ cũng góp ý ghi "
                  "rõ chỉ số nào tăng là xấu; đó là cải tiến tôi làm sau study. Trước study, đi qua app theo vai đã tìm và sửa bốn lỗi, ba lỗi trong "
                  "đó làm lộ tương lai hoặc lộ nhiệm vụ.")
else:
    res_rows = "<tr><td>US1 · số nước đúng / 3</td><td>[__]</td><td>[__]</td></tr><tr><td>US2 · tỷ lệ đúng</td><td>[__]</td><td>[__]</td></tr>"
    n_people, title = 3, "Người dùng thật nói gì"
    study_note = "CẦN ĐIỀN: kết quả mini user study."
said = ["US1 dễ: chỉ cần nhìn ô nào đỏ hoặc cao nhất.",
        "US2 khó: nhiều chỉ số, không biết chỉ số nào tăng là xấu.",
        "5 giai đoạn giống nhất đều “không” mà vẫn khủng hoảng; cú sốc có thể ập đến không báo trước.",
        "Bản đồ trạng thái khó đọc, ít thông tin."]
said_html = "".join(f'<p class="small">· {x}</p>' for x in said)
write("evaluation", f"""
<section id="evaluation" class="alt" data-transition="fade" style="gap:24px;">
<p class="eyebrow">Đánh giá · mini user study, {n_people} người không chuyên</p>
<h2>{title}</h2>
<div class="row" style="gap:48px; align-items:flex-start;">
<div class="col" style="gap:12px; width:808px;"><table class="mini"><tr><th>Chỉ số</th><th>ATLAS</th><th>Baseline</th></tr>{res_rows}</table>
<p class="small">Bộ S2 khó hơn hẳn ở cả hai giao diện, và ATLAS gặp nó hai lần; trong từng bộ, baseline vẫn bằng hoặc cao hơn ở US2.</p></div>
<div class="card" style="width:760px;"><h3>Người dùng nói</h3>{said_html}</div>
</div>
<p class="small">Sau study, theo góp ý: thêm nhãn “↑ xấu / ↓ xấu” và bảng giải thích chỉ số bằng lời thường ở cả hai giao diện.</p>
<p class="small">Trước study: đi qua app theo nhiệm vụ và theo vai đã sửa 4 lỗi (Module 1–3 lộ tương lai ở chế độ Blind; nhiệm vụ hiện trước khi nhập mã; thanh bên gây nhầm).</p>
<p class="foot">Chỉ mô tả, không kiểm định. Chi tiết: docs/ket_qua_user_study.md, trang 11.</p>
{notes(study_note)}
</section>""")

# ================================================================== 13 limits
lim = [("Ngưỡng σ gộp cho mọi nước", "ngưỡng riêng từng nước, độ nhạy khác nhau"),
       ("Nhãn theo mất giá cộng dồn 12 tháng", "bỏ sót mất giá dàn trải (Brazil, Nam Phi 2015)"),
       ("Mở rộng danh sách làn sóng", "14/32 đợt 3σ ngoài mọi làn sóng"),
       ("Baseline mạnh hơn", "baseline không xem được lịch sử nước khác"),
       ("Ablation có / không nợ ngắn hạn", "proxy yếu ở Argentina, Thái Lan, Nam Phi"),
       ("Lợi suất 10 năm cho lực Fed", "không thấy cú sốc taper tantrum 2013"),
       ("Loại định giá khỏi dự trữ", "7/32 đợt khởi phát do dự trữ nhiều hơn tỷ giá")]
trs = "\n".join(f"<tr><td>{a}</td><td>{c}</td></tr>" for a, c in lim)
write("limits", f"""
<section id="limits" data-transition="fade" style="gap:24px;">
<p class="eyebrow">Giới hạn</p>
<h2>Bảy hướng cố ý để lại, vì làm lúc này là đổi kết quả sau khi đã xem số liệu</h2>
<table>
<tr><th style="width:45%;">Hướng chưa làm</th><th style="width:55%;">Hạn chế nó để lại</th></tr>
{trs}
</table>
<p>Ngoài ra: {n3} đợt 3σ, dồn ở 1997 và 2008; Blind Replay là giả thời gian thực; đối chiếu Laeven & Valencia chỉ ở mức mô tả; user study chỉ 3 người, đều không chuyên.</p>
{notes(f"Thời lượng 30 giây. Lời thoại: Đây là mô tả, không phải dự báo. Hạn chế chính: chỉ {n3} đợt 3σ, dồn ở 1997 và 2008, và 14 đợt nằm ngoài mọi làn sóng đã định nghĩa; Blind Replay là giả thời gian thực. Có bảy hướng tôi cố ý không làm thêm để không đổi kết quả sau khi đã xem số liệu.")}
</section>""")

# ================================================================== 14 end
write("end", f"""
<section id="end" class="dark" style="justify-content:center; gap:40px;">
<p class="eyebrow">Kết</p>
<p class="quote">App thu hẹp nơi cần nhìn và cho thấy căn cứ tới đâu. Nó không thay người ra quyết định.</p>
<p class="lead">Bước tiếp theo: dự báo ngoài mẫu với dữ liệu theo phiên bản công bố, một baseline mạnh hơn, và thử lại với người dùng chuyên môn.</p>
<p>App: [link Streamlit] · Mã nguồn: [link repo, sau user study] · Cảm ơn thầy cô, em xin nhận câu hỏi.</p>
{notes("Thời lượng 15 giây. Kết và chuyển sang hỏi đáp.")}
</section>""")

# ================================================================== 6 slide từng là dự phòng, nay nằm trong luồng chính
SCALE = 2.6
m18, d18 = window_mean(zfed, "2017-06", "2018-08"), debt("2017-06", "2018-08")
assert set(m18.sort_values(ascending=False).index[:2]) == {"ARG", "TUR"}
assert {("ARG", "2018-08", 3.0), ("TUR", "2018-08", 3.0), ("ZAF", "2018-08", 2.0)} <= onsets
tags18 = {"ARG": f"3σ, 8/2018 · nợ NH {d18['ARG']:.0f}%", "TUR": f"3σ, 8/2018 · nợ NH {d18['TUR']:.0f}%",
          "ZAF": f"2σ, 8/2018 · nợ NH {d18['ZAF']:.0f}%"}
write("fed-exposure", f"""
<section id="fed-exposure" data-transition="fade" style="gap:24px;">
<p class="eyebrow">Vai 1 · Module 2, toàn lịch sử, 6/2017–8/2018</p>
<h2>Cả giai đoạn Fed tăng: Argentina và Thổ Nhĩ Kỳ hứng nhiều nhất</h2>
{bars(m18, d18, tags18, SCALE)}
<p class="foot">Thanh: z trung bình lực Fed hiệu dụng, chế độ Historical (dùng cả tháng sau 2/2018). Cam: khởi phát.</p>
{notes(f"Thời lượng 45 giây. Lời thoại: slide trước đứng ở tháng 2/2018; giờ nhìn cả giai đoạn Fed tăng. Nợ ngắn hạn so với dự trữ trung bình 6/2017–8/2018: Argentina {d18['ARG']:.0f}%, Thổ Nhĩ Kỳ {d18['TUR']:.0f}%, Brazil {d18['BRA']:.0f}%. Tháng 8/2018 Argentina và Thổ Nhĩ Kỳ khởi phát 3σ, Nam Phi vượt 2σ. Hàn Quốc, Philippines và Brazil ở cuối bảng và không có đợt nào. Slide này dùng toàn lịch sử, khác slide trước đứng ở 2/2018 (Blind Replay).")}
</section>""")

m22, d22 = window_mean(zfed, "2022-03", "2023-07"), debt("2022-03", "2023-07")
on22 = sorted((c, m) for c, m, k in onsets if k == 3.0 and "2022-03" <= m <= "2024-12")
assert on22 == [("ARG", "2023-12"), ("CHL", "2022-06")]
tags22 = {"CHL": "3σ, 6/2022", "ARG": "3σ, 12/2023"}
write("fed-contrast", f"""
<section id="fed-contrast" data-transition="fade" style="gap:24px;">
<p class="eyebrow">Vai 1 · đối chiếu 3/2022–7/2023</p>
<h2>Lực lớn nhất 30 năm, cùng thứ tự phơi nhiễm, nhưng chỉ hai đợt 3σ</h2>
{bars(m22, d22, tags22, SCALE)}
<p class="foot">Cùng thang với slide trước. Thổ Nhĩ Kỳ đứng đầu nhưng không có đợt 3σ trong giai đoạn này. Lực lớn không tự kéo theo đổ vỡ.</p>
{notes(f"Thời lượng 45 giây. Lời thoại: nếu năm 2022 Fed tăng mạnh hơn nhiều thì sao? Fed nâng từ {vn(ff['2022-03'].iloc[0])}% lên {vn(ff['2023-07'].iloc[0])}%. Thứ tự phơi nhiễm gần như giữ nguyên: Thổ Nhĩ Kỳ, Argentina, Nam Phi, Chile. Nhưng ở ngưỡng 3σ chỉ có Chile (6/2022) và Argentina (12/2023, trùng đợt phá giá trong nước sau bầu cử). Lực lớn không tự kéo theo đổ vỡ; đây là trùng khớp mô tả, không phải nhân quả. Không dùng ví dụ Fed 2013 vì chuỗi lãi suất Fed phẳng năm đó.")}
</section>""")

v08 = zvix.loc[:, "2008-10-01"]
on08 = sorted(c for c, m, k in onsets if k == 3.0 and m == "2008-10")
assert len(on08) == 6
tags08 = {c: "khởi phát 3σ, 10/2008" for c in on08}
write("who", f"""
<section id="who" class="alt" data-transition="fade" style="gap:24px;">
<p class="eyebrow">Vai 1 · Module 2, tab VIX × mở cửa tài khoản vốn, 10/2008</p>
<h2>Cùng một cú sốc, không đập đều: 6 nước khởi phát trong một tháng</h2>
{bars(v08, None, tags08, max(v08.max(), 0.01) * 1.05, default=lambda c: f'z {vn(v08[c])}')}
<p class="foot">Thanh: z của lực VIX hiệu dụng tháng 10/2008 (mỗi lực chỉ nhân với một biến phơi nhiễm). Thanh không đánh dấu: không khởi phát trong tháng.</p>
{notes("Thời lượng 45 giây. Lời thoại: cùng một lực toàn cầu không đập đều lên các nước, và tháng 10/2008 là ví dụ. Tháng 10/2008: bản đồ đánh dấu đúng 6 nước khởi phát trong tháng. Ở tab VIX, lực nhân với độ mở cửa vốn. Tab giá dầu: nước nhập khẩu và xuất khẩu nhiên liệu ngược màu nhau. Demo: bấm một nước trên bản đồ để hàng của nó sáng lên ở heatmap.")}
</section>""")

pca = (ROOT / "reports/pca_summary.md").read_text(encoding="utf-8")
pc12 = float(re.search(r"PC1\+PC2 = ([\d.]+)%", pca).group(1))
trust = float(re.search(r"\*\*(0\.\d+)\*\* \(1 là hoàn hảo\)", pca).group(1))
ss = pd.read_csv(PROCESSED_DIR / "state_space_historical.csv", parse_dates=["date"])
ss = ss[ss.country.isin(core)]
SW, SH = 900, 600
x0, x1 = ss.PC1.quantile(0.005), ss.PC1.quantile(0.995)
y0_, y1 = ss.PC2.quantile(0.005), ss.PC2.quantile(0.995)


def pts(df, n, seed):
    d = df.sample(min(n, len(df)), random_state=seed)
    d = d[(d.PC1 >= x0) & (d.PC1 <= x1) & (d.PC2 >= y0_) & (d.PC2 <= y1)]
    X = (d.PC1 - x0) / (x1 - x0) * (SW - 20) + 10
    Y = SH - ((d.PC2 - y0_) / (y1 - y0_) * (SH - 20) + 10)
    return "".join(f"M{a:.0f} {b:.0f}h0" for a, b in zip(X, Y, strict=True))


normal = pts(ss[ss.phase_3s == "normal"], 1400, 1)
pre = pts(ss[ss.phase_3s == "pre"], 400, 2)
svgm = (f'<svg aria-label="Bản đồ trạng thái PC1–PC2: tháng tiền khủng hoảng (cam) chồng lên tháng bình thường (xám)" width="{SW}" height="{SH}" '
        f'viewBox="0 0 {SW} {SH}" xmlns="http://www.w3.org/2000/svg">'
        f'<path d="{normal}" stroke="#B9C0C8" stroke-width="9" stroke-linecap="round"/>'
        f'<path d="{pre}" stroke="{ORANGE}" stroke-width="10" stroke-linecap="round"/></svg>')
assert len(svgm) < 50000, len(svgm)
write("map", f"""
<section id="map" data-transition="fade">
<p class="eyebrow">Vai 2 · Module 3 · Economic State Space</p>
<h2>Tháng tiền khủng hoảng không tụ thành vùng riêng</h2>
<div class="row" style="align-items:flex-start;">
{svgm}
<div class="col grow">
<div class="stat"><p class="big">{vn(pc12, 1)}%</p><p>phương sai giữ lại trên bản đồ 2D (PC1 + PC2)</p></div>
<div class="stat"><p class="big">{vn(trust)}</p><p>độ tin cậy của bản chiếu (1 là hoàn hảo)</p></div>
<div class="stat"><p class="big">{vn(auc_h)} / {vn(auc_b)}</p><p>AUC mô tả của Lift, historical / blind (0,5 là ngẫu nhiên)</p></div>
</div>
</div>
<p class="foot">Chấm xám: tháng bình thường (mẫu 1.400); chấm cam: tháng trong 12 tháng trước khởi phát 3σ (mẫu 400). Lift tính trên không gian gốc.</p>
{notes(f"Thời lượng 45 giây. Lời thoại: sang vai chuyên viên, trước hết là bản đồ trạng thái của Module 3. Bản đồ 2D giữ {vn(pc12, 1)}% phương sai, độ tin cậy {vn(trust)}. Tháng tiền khủng hoảng chồng lên tháng bình thường. Giá trị của bản đồ là quỹ đạo và giai đoạn tương tự, không phải một vùng nguy hiểm tách bạch.")}
</section>""")

frame = fp.build_metric_frame()
win = fp.severity_windows(frame, eps)
waves = ["1997", "2008", "2020", "2022"]
PW, PH = 380, 300
allv = []
meds = {}
for w in waves:
    for sev in ("nang", "nhe"):
        g = win[(win.wave == w) & (win.severity == sev)]
        if len(g):
            m = g.groupby("rel")["pressure"].median().rolling(3, center=True, min_periods=1).mean()
            meds[(w, sev)] = (m, g.episode.nunique())
            allv += m.dropna().tolist()
plo, phi = min(allv) - 0.05, max(allv) + 0.05
bt = {sev: fp.buildup_table(g).set_index("wave") for sev, g in win.groupby("severity")}


def panel_svg(w):
    out = [f'<line x1="{(24 / 36) * PW:.1f}" y1="0" x2="{(24 / 36) * PW:.1f}" y2="{PH}" stroke="{INK}" stroke-width="2" stroke-dasharray="4 6"/>',
           f'<line x1="0" y1="{PH - (0 - plo) / (phi - plo) * PH:.1f}" x2="{PW}" y2="{PH - (0 - plo) / (phi - plo) * PH:.1f}" stroke="#C9CED6" stroke-width="2"/>']
    for sev, col, dash, sw in (("nhe", BLUE, "10 8", 4), ("nang", INK, "", 5)):
        if (w, sev) not in meds:
            continue
        m, _ = meds[(w, sev)]
        m = m.dropna()
        d = "M" + " L".join(f"{(r + 24) / 36 * PW:.1f} {PH - (v - plo) / (phi - plo) * PH:.1f}" for r, v in m.items())
        out.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw}"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")
    return (f'<svg aria-label="Làn sóng {w}: áp lực ngoại lực hiệu dụng, trung vị đợt nặng (liền) và đợt chỉ vượt 2σ (đứt), −24 đến +12 tháng" '
            f'width="{PW}" height="{PH}" viewBox="0 0 {PW} {PH}" xmlns="http://www.w3.org/2000/svg">' + "".join(out) + "</svg>")


cols = []
for w in waves:
    nh = meds.get((w, "nang"), (None, 0))[1]
    nm = meds.get((w, "nhe"), (None, 0))[1]
    gh = bt["nang"].loc[w, "tang_xa_den_gan"]
    gm = bt["nhe"].loc[w, "tang_xa_den_gan"]
    cols.append(f'<div class="col" style="gap:12px; width:{PW}px;"><h3>{w}</h3><p class="small">nặng {nh} · chỉ 2σ {nm}</p>{panel_svg(w)}'
                f'<p class="small">tích tụ xa→gần: <b>{vn(gh, 2, True)}</b> / <span style="color:{BLUE};"><b>{vn(gm, 2, True)}</b></span></p></div>')
write("fingerprint", f"""
<section id="fingerprint" data-transition="fade" style="gap:24px;">
<p class="eyebrow">Căn cứ · Module 4, chế độ “Nặng vs chỉ vượt 2σ”</p>
<h2>1997 tích tụ dần ở cả đợt nặng lẫn đợt nhẹ; 2020 ập đến không báo trước</h2>
<div class="row" style="gap:48px;">
{"".join(cols)}
</div>
<p class="foot">Nét liền: đợt nặng (3σ); nét đứt xanh: đợt chỉ vượt 2σ, hai nhóm không chung đợt. Trục ngang −24…+12 tháng quanh khởi phát.</p>
{notes(f"Thời lượng 1 phút. Lời thoại: các làn sóng có giống nhau không? Mỗi ô là một làn sóng, cùng thang đo. Nhãn chính là 3σ; so đợt nặng với các đợt chỉ vượt 2σ, hai nhóm không chung đợt nào. 1997: cả hai nhóm tích tụ {vn(bt['nang'].loc['1997', 'tang_xa_den_gan'], 2, True)} từ xa đến gần. 2020: không có tích tụ, khủng hoảng ập đến cùng cú sốc. Các ô 1 đến 2 đợt không phải mẫu hình chung.")}
</section>""")

# ---------------------------------------------------------------- nhãn có đáng tin không (L&V 2018, Chile 8/2007)
lvc = pd.read_csv(ROOT / "reports/laeven_valencia_currency_check.csv", encoding="utf-8-sig")
lve = pd.read_csv(ROOT / "reports/laeven_valencia_currency_check_emp.csv", encoding="utf-8-sig")
n_lv, n_lv3 = len(lvc), int(lvc.emp3_near.notna().sum())
n_lv32 = int((lvc.emp3_near.notna() | lvc.emp2_near.notna()).sum())
n_e, n_e_lv = len(lve), int(lve.lv_start_near.notna().sum())
write("labels", f"""
<section id="labels" data-transition="fade" style="gap:24px;">
<p class="eyebrow">Dữ liệu · trang 12 “Đối chiếu nhãn”</p>
<h2>Nhãn EMP khớp phần lớn khủng hoảng tiền tệ của Laeven & Valencia, lệch ở chỗ định nghĩa khác</h2>
<div class="row" style="gap:48px;">
<div class="stat"><p class="big orange">{n_lv3}/{n_lv}</p><p>khủng hoảng tiền tệ L&V 2018 (1995–2017) có đợt EMP 3σ gần ({n_lv32}/{n_lv} nếu tính 2σ)</p></div>
<div class="stat"><p class="big">{n_e_lv}/{n_e}</p><p>đợt EMP 3σ đến 2017 có khủng hoảng L&V gần; phần lệch dồn ở Ấn Độ và Chile, hai nước L&V không ghi khủng hoảng nào</p></div>
</div>
<div class="card"><h3>Chile 8/2007: dự trữ giảm 15% trong một tháng, tỷ giá đứng yên</h3>
<p class="small">Bản tin tháng 11/2007 của Ngân hàng Trung ương Chile (tr. 99): dự trữ giảm 2.819 triệu USD, trong đó 2.726 triệu do ngân hàng thương mại rút tiền gửi đô la tại ngân hàng trung ương; bán ngoại tệ bằng 0. Nhãn đúng công thức nhưng không phải áp lực lên đồng peso: đây là giới hạn của thành phần dự trữ.</p></div>
<p class="foot">L&V theo năm, EMP theo tháng; cửa sổ ghép ±1 năm đặt trước. L&V không phải đáp án. Nguồn: trang 12.</p>
{notes("Thời lượng 1 phút. Lời thoại: trước khi dùng nhãn EMP, cần biết nó có đáng tin không. Đối chiếu ở mức mô tả với Laeven và Valencia 2018 (khủng hoảng tiền tệ theo năm, đến 2017). Bốn kiểu lệch đều do định nghĩa, không thấy lỗi tính. Ca Chile 8/2007 đã xác minh nguyên nhân từ nguồn của ngân hàng trung ương. Nhãn chốt từ đầu nên không chỉnh theo L&V.")}
</section>""")

# ================================================================== DECK GIỮA KỲ (--midterm): rubric 1.1–1.3, dùng lại roles, data, design
if MIDTERM:
    from crisis_atlas.viz import catalog

    MID = ["m-cover", "context", "classify", "data", "m-roles", "choice-us1", "choice-us2", "design", "preatt", "gestalt",
           "modules", "progress", "m-end"]

    def fig(key, w, alt):  # ảnh biểu đồ thật của app, tỉ lệ 16:9
        return f'<img class="shot" src="{BLOBS[key]}" alt="{alt}" style="width:{w}px; height:{round(w * 9 / 16)}px;">'
    wc = data.load_episodes(3.0).wave.astype(str).value_counts()

    write("m-cover", f"""
<section id="m-cover" class="dark" data-transition="fade" style="justify-content:center;">
<p class="eyebrow">Đồ án môn Trực quan hóa dữ liệu · Báo cáo giữa kỳ</p>
<h1>CRISIS ATLAS</h1>
<p class="lead">Ngoại lực toàn cầu và hành trình của 12 nền kinh tế mới nổi trước các đợt áp lực ngoại hối, 1995–2024</p>
<p>[Họ và tên] · [Mã sinh viên] · GVHD: [Tên giảng viên] · [Ngày trình bày]</p>
{notes("Chào thầy cô. Phần giữa kỳ trình bày bối cảnh, dữ liệu, hai user story, cách chọn biểu đồ, wireframe, thuộc tính tiền chú ý và Gestalt, rồi demo nhanh app. Thời lượng khoảng 10 phút.")}
</section>""")

    write("context", f"""
<section id="context" data-transition="fade">
<p class="eyebrow">Bối cảnh · rubric 1.1</p>
<h2>Khủng hoảng tiền tệ ở nước mới nổi lặp lại theo làn sóng, cùng lúc ngoại lực toàn cầu dâng lên</h2>
<div class="row" style="gap:48px; align-items:flex-start;">
{fig('m1_spectrum', 1000, 'Module 1: năm lực toàn cầu theo tháng 1995–2024, kèm số nước khởi phát khủng hoảng mỗi tháng và các làn sóng')}
<div class="col" style="gap:28px; width:616px;">
<div class="stat"><p class="big orange">{n3}</p><p>đợt áp lực ngoại hối 3σ ở 12 nước, 1995–2024</p></div>
<div class="stat"><p class="big">{int(wc.get('1997', 0))} · {int(wc.get('2008', 0))}</p><p>đợt trong làn sóng 1997 và 2008 (cột cao ở thanh dưới)</p></div>
<div class="stat"><p class="big blue">{int(wc.get('none', 0))}/{n3}</p><p>đợt nằm ngoài mọi làn sóng đã biết</p></div>
</div>
</div>
<p class="foot">Hình: Module 1 của app. Cam = lực cao hơn bình thường; khung chấm = làn sóng; thanh dưới = số nước khởi phát trong tháng.</p>
{notes(f"Thời lượng 1 phút. Lời thoại: Khủng hoảng tiền tệ ở các nền kinh tế mới nổi không xảy ra lẻ tẻ. Trong 12 nước và 30 năm dữ liệu, có {n3} đợt áp lực ngoại hối vượt ngưỡng 3σ; làn sóng 1997 có {int(wc.get('1997', 0))} đợt, làn sóng 2008 có {int(wc.get('2008', 0))}, và {int(wc.get('none', 0))} đợt nằm ngoài mọi làn sóng đã biết. Hình này là Module 1 của app: mỗi hàng một lực toàn cầu, cam là cao hơn bình thường, khung chấm là làn sóng, thanh dưới là số nước khởi phát mỗi tháng. Cách xem thường gặp là hàng chục biểu đồ chuỗi thời gian rời rạc: người xem phải tự ghép lại, khó tách ngoại lực toàn cầu khỏi điểm yếu trong nước, và dễ nhìn lại như người đã biết kết cục. Đồ án đặt mỗi nước ở mỗi tháng lên một bản đồ chung và tách ngoại lực theo kênh truyền dẫn. Đây là công cụ mô tả, không dự báo.")}
</section>""")

    kinds = [("Định danh", ["Quốc gia (mã ISO-3)", "Pha", "Làn sóng"], "màu và marker theo pha; mỗi nước một hàng"),
             ("Thứ tự", ["Ngưỡng 2σ < 3σ"], "nét liền (3σ) và nét đứt (chỉ 2σ) ở Module 4"),
             ("Khoảng", ["EMP", "thay đổi lãi suất Fed", "ngoại lực hiệu dụng (z)"], "thang phân kỳ xanh dương – cam quanh 0"),
             ("Tỉ lệ", ["VIX", "nợ ngắn hạn / dự trữ", "Neighborhood Lift"], "vị trí trên trục từ 0; Lift so với 1"),
             ("Thời gian", ["Tháng 1995–2024", "biến năm có từ tháng công bố"], "trục ngang, thanh trượt, small multiples"),
             ("Không gian", ["12 nước trên bản đồ"], "bản đồ choropleth, bấm nước để chọn")]
    from crisis_atlas.viz import colors as vc

    pc = vc.PHASE_COLORS
    stops = "".join(f'<stop offset="{o:.2f}" stop-color="{c}"/>' for o, c in vc.DIVERGING)

    def sw(body):
        return f'<svg aria-label="mẫu mã hóa" width="200" height="44" viewBox="0 0 200 44" xmlns="http://www.w3.org/2000/svg">{body}</svg>'

    swatch = {
        "Định danh": sw(f'<circle cx="22" cy="22" r="11" fill="{pc["normal"]}"/><path d="M70 10 L82 34 L58 34 Z" fill="{pc["pre"]}"/>'
                        f'<path d="M106 12 L126 32 M126 12 L106 32" stroke="{pc["crisis"]}" stroke-width="6"/>'
                        f'<rect x="150" y="11" width="22" height="22" fill="{pc["post"]}"/>'),
        "Thứ tự": sw(f'<line x1="8" y1="14" x2="192" y2="14" stroke="{INK}" stroke-width="5"/>'
                     f'<line x1="8" y1="32" x2="192" y2="32" stroke="{BLUE}" stroke-width="4" stroke-dasharray="12 8"/>'),
        "Khoảng": sw(f'<defs><linearGradient id="dv" x1="0" x2="1">{stops}</linearGradient></defs>'
                     f'<rect x="4" y="8" width="192" height="28" fill="url(#dv)"/><line x1="100" y1="2" x2="100" y2="42" stroke="{INK}" stroke-width="2"/>'),
        "Tỉ lệ": sw(f'<line x1="6" y1="40" x2="194" y2="40" stroke="{INK}" stroke-width="2"/>'
                    + "".join(f'<rect x="{14 + k * 46}" y="{40 - h}" width="30" height="{h}" fill="{GHOST if k < 3 else ORANGE}"/>'
                              for k, h in enumerate((10, 18, 26, 36)))),
        "Thời gian": sw(f'<line x1="6" y1="30" x2="194" y2="30" stroke="{INK}" stroke-width="2"/>'
                        + "".join(f'<line x1="{x}" y1="22" x2="{x}" y2="38" stroke="{INK}" stroke-width="2"/>' for x in (16, 62, 108, 154, 190))
                        + f'<path d="M10 20 L50 14 L90 18 L130 8 L170 12 L190 4" fill="none" stroke="{BLUE}" stroke-width="3"/>'),
        "Không gian": f'<img class="shot" src="{BLOBS["map_2008"]}" alt="Bản đồ 12 nước" style="width:120px; height:68px;">',
    }
    krow = "".join(f"<tr><td><b>{k}</b></td><td>{', '.join(v)}</td><td>{e}</td><td>{swatch[k]}</td></tr>" for k, v, e in kinds)
    write("classify", f"""
<section id="classify" class="alt" data-transition="fade" style="gap:24px;">
<p class="eyebrow">Phân loại dữ liệu · rubric 1.1</p>
<h2>Mỗi kiểu dữ liệu một cách mã hóa trên màn hình</h2>
<table class="mini"><tr><th style="width:14%;">Kiểu dữ liệu</th><th style="width:32%;">Biến trong đồ án (ví dụ)</th><th style="width:38%;">Mã hóa trên app</th><th>Trông như thế nào</th></tr>{krow}</table>
<p class="foot">{len(catalog.VARIABLES)} biến, 4 nhóm: G lực toàn cầu · B phơi nhiễm · V dễ tổn thương · R chống chịu. Bảng đầy đủ: trang 8 của app.</p>
{notes(f"Thời lượng 1 phút. Lời thoại: Đồ án có {len(catalog.VARIABLES)} biến, chia bốn nhóm: lực toàn cầu, phơi nhiễm, dễ tổn thương và chống chịu, cộng nhãn. Theo kiểu dữ liệu: định danh là quốc gia, pha khủng hoảng, làn sóng, nên dùng màu và marker; thứ tự là ngưỡng 2σ nhỏ hơn 3σ; khoảng là EMP và ngoại lực theo z-score, có điểm 0 nhưng 0 không phải là không có gì, nên dùng thang phân kỳ quanh 0; tỉ lệ là VIX, nợ ngắn hạn so với dự trữ và Lift, có điểm 0 thật; thời gian là tháng, với biến năm chỉ xuất hiện từ tháng công bố; không gian là 12 nước trên bản đồ. Bảng đầy đủ ở trang 8 của app.")}
</section>""")

    ia = rp.row_index(rd, "ARG", NOW)
    an = rp.analog_table(rd, ia)
    an_rows = "".join(f"<tr><td>{NAMES[r.country]} {r.date:%Y-%m}</td><td>{'có' if r.outcome == 'có' else 'không'}</td></tr>"
                      for r in an.itertuples())
    an_table = (f'<table class="mini" style="width:448px;"><tr><th>Giống Argentina {mon(NOW)}</th><th>Khủng hoảng sau?</th></tr>'
                f'{an_rows}</table>')
    CHOICE_VIS = {
        "US1": [fig("m1_spectrum", 448, "Module 1: heatmap 5 lực × tháng"), fig("m2_fed", 448, "Module 2: heatmap nước × tháng, kênh Fed"),
                fig("map_2008", 448, "Bản đồ tháng 10/2008, kênh VIX"), fig("m2_vix", 448, "Module 2 kênh VIX: chấm là tháng khởi phát")],
        "US2": [fig("m3_state", 448, "Module 3: bản đồ trạng thái PCA theo pha"), an_table,
                fig("m4_severity", 448, "Module 4: small multiples theo làn sóng"), fig("m3_liftk", 448, "Lift theo thời gian kèm dải qua k")],
    }

    # ---- hai user story: mỗi vai kèm màn hình mà vai đó dùng
    role_vis = {"US1": ("m2_fed", "Module 2, kênh Fed × nợ ngắn hạn/dự trữ: nước nào hứng nặng nhất"),
                "US2": ("m5_series", "Blind Replay, Thổ Nhĩ Kỳ 2/2018: chỉ thấy dữ liệu tới tháng đó")}
    rrows = "".join(
        f'<div class="row" style="gap:48px; align-items:center;"><div class="col" style="gap:8px; width:1096px;">'
        f'<p class="eyebrow">{sid} · {us[sid]["level"]}</p><h3 style="font-size:30px;">{us[sid]["role"].capitalize()}</h3>'
        f'<p class="small">“{us[sid]["text"]}”</p></div>{fig(role_vis[sid][0], 520, role_vis[sid][1])}</div>'
        for sid in ("US1", "US2"))
    write("m-roles", f"""
<section id="m-roles" data-transition="fade" style="gap:28px;">
<p class="eyebrow">Hai user story · rubric 1.2</p>
<h2>Hai vai, hai việc, hai màn hình chính</h2>
{rrows}
{notes("Thời lượng 1 phút. Lời thoại: Đồ án phục vụ hai người dùng. Giám đốc rủi ro của một quỹ cần biết ngoại lực nào đang tích tụ và nước nào hứng nặng nhất, để giảm tỷ trọng trước khi áp lực bùng phát; màn hình chính của vai này là Module 2, ở đây là kênh Fed nhân với nợ ngắn hạn so với dự trữ. Chuyên viên phân tích xem từng nước so với các giai đoạn lịch sử tương tự để viết cảnh báo có căn cứ; màn hình chính là Blind Replay, chỉ thấy dữ liệu tới tháng đang xem. Hai câu chuyện được viết nguyên văn trên slide.")}
</section>""")

    for sid, slide_id, title in (("US1", "choice-us1", "US1 · Mỗi câu hỏi của giám đốc rủi ro gắn một nhóm biểu đồ"),
                                 ("US2", "choice-us2", "US2 · Mỗi câu hỏi của chuyên viên gắn một nhóm biểu đồ")):
        why = " ".join(f"{q} {why}" for q, _d, _g, _a, why in stories.CHART_CHOICES[sid])
        cells = []
        for (q, _d, g, a, _why), vis in zip(stories.CHART_CHOICES[sid], CHOICE_VIS[sid], strict=True):
            cells.append(f'<div class="row" style="gap:24px; width:808px; align-items:flex-start;">{vis}'
                         f'<div class="col" style="gap:10px; width:336px;"><h3 style="font-size:28px;">{q}</h3>'
                         f'<p class="small"><b>{g}</b></p><p class="small">{a}</p></div></div>')
        grid = (f'<div class="col" style="gap:28px;"><div class="row" style="gap:48px;">{cells[0]}{cells[1]}</div>'
                f'<div class="row" style="gap:48px;">{cells[2]}{cells[3]}</div></div>')
        write(slide_id, f"""
<section id="{slide_id}" data-transition="fade" style="gap:24px;">
<p class="eyebrow">Chọn nhóm biểu đồ · rubric 1.3</p>
<h2>{title}</h2>
{grid}
<p class="foot">Mọi hình là biểu đồ thật của app. Lý do chọn từng nhóm: trang 10 và ghi chú thuyết trình.</p>
{notes(f"Thời lượng 45 giây. Lời thoại, theo từng dòng: {why}")}
</section>""")

    pre = [("color_intensity", 520, 268, "Màu và cường độ", "Khối cam của Module 1 nổi lên trên nền gần trắng: ngoại lực cao hơn bình thường."),
           ("outline_figure_ground", 520, 245, "Độ dày viền", "Bản đồ 10/2008: viền đỏ sẫm dày đánh dấu đúng 6 nước khởi phát trong tháng."),
           ("shape_similarity", 520, 328, "Hình dạng (marker)", "Bốn pha khác marker và màu, nên in trắng đen vẫn phân biệt được.")]
    pre_html = "".join(f'<div class="col" style="gap:12px; width:520px;"><img class="shot" src="{BLOBS[k]}" alt="{c}" style="width:{w}px; height:{h}px;">'
                       f'<h3>{t}</h3><p class="small">{c}</p></div>' for k, w, h, t, c in pre)
    write("preatt", f"""
<section id="preatt" class="alt" data-transition="fade" style="gap:24px;">
<p class="eyebrow">Thuộc tính tiền chú ý · rubric 1.3</p>
<h2>Màu, cường độ, viền và hình dạng kéo mắt tới chỗ cần xem trước khi kịp đọc</h2>
<div class="row" style="gap:52px; align-items:flex-start;">{pre_html}</div>
<p class="foot">Thêm: kích cỡ (quỹ đạo Module 3 to dần về hiện tại), vị trí so với mốc (forest plot quanh 0). Bảng đầy đủ: trang 10.</p>
{notes("Thời lượng 45 giây. Lời thoại: Thuộc tính tiền chú ý là những gì mắt bắt được trước khi kịp đọc. Màu và cường độ: trên Module 1, khối cam nổi lên trên nền gần trắng, và ô càng đậm thì càng bất thường. Độ dày viền: trên bản đồ tháng 10/2008, viền đỏ sẫm dày đánh dấu đúng 6 nước khởi phát. Hình dạng: bốn pha dùng bốn marker khác nhau, nên in trắng đen vẫn đọc được. Ngoài ra còn kích cỡ ở quỹ đạo Module 3 và vị trí so với mốc 0 ở forest plot.")}
</section>""")

    ges = [("proximity", 195, 252, "Gần", "Tên kênh ghi ngay ở đầu đường, cùng màu với đường: không phải dò chú giải."),
           ("enclosure", 230, 299, "Bao quanh", "Viền chấm quanh các làn sóng khủng hoảng gom các tháng cùng một đợt."),
           ("continuity", 520, 266, "Liên tục", "Mắt đi theo từng đường chuỗi thời gian và đuôi quỹ đạo ở Module 3.")]
    ges_html = "".join(f'<div class="col" style="gap:12px; width:{max(w, 300)}px;"><img class="shot" src="{BLOBS[k]}" alt="{c}" style="width:{w}px; height:{h}px;">'
                       f'<h3>{t}</h3><p class="small">{c}</p></div>' for k, w, h, t, c in ges)
    write("gestalt", f"""
<section id="gestalt" data-transition="fade" style="gap:24px;">
<p class="eyebrow">Nguyên lý Gestalt · rubric 1.3</p>
<h2>Gần, bao quanh, liên tục, tương đồng và nền–hình giúp mắt tự nhóm thông tin</h2>
<div class="row" style="gap:52px; align-items:flex-start;">{ges_html}
<div class="col" style="gap:16px; width:420px;"><div class="card"><h3>Tương đồng</h3><p class="small">Cùng màu và kiểu nét là cùng một kênh ở mọi ô; cùng marker là cùng pha ở mọi module.</p></div>
<div class="card"><h3>Nền – hình</h3><p class="small">Trên bản đồ, nước ngoài 12 nước xám rất nhạt nên 12 nước nổi lên.</p></div></div>
</div>
<p class="foot">Bảng đầy đủ và ảnh minh họa: trang 10 của app.</p>
{notes("Thời lượng 45 giây. Lời thoại: Gestalt là cách mắt tự nhóm các thứ lại. Gần: tên kênh ghi ngay ở đầu đường nên không phải nhìn qua lại chú giải. Bao quanh: viền chấm quanh mỗi làn sóng khủng hoảng gom các tháng của cùng một đợt. Liên tục: mắt đi theo từng đường. Tương đồng: cùng màu, cùng nét là cùng một kênh ở mọi ô; cùng marker là cùng pha. Nền và hình: trên bản đồ, các nước ngoài phân tích xám rất nhạt nên 12 nước nổi lên.")}
</section>""")

    mods = [("1", "Global Force Spectrum", "5 lực toàn cầu theo tháng"), ("2", "Exposure Matrix", "lực × phơi nhiễm của từng nước, bản đồ"),
            ("3", "Economic State Space", "bản đồ trạng thái và Lift"), ("4", "Crisis Fingerprint", "các làn sóng giống hay khác"),
            ("5", "Blind Replay", "nhìn như người ở thời điểm đó")]
    mod_img = {"1": "m1_spectrum", "2": "m2_fed", "3": "m3_state", "4": "m4_severity", "5": "m5_series"}
    mcards = "\n".join(f'<div class="col" style="gap:10px; width:312px;">{fig(mod_img[n], 312, t)}<p class="eyebrow">Module {n}</p>'
                        f'<h3 style="font-size:28px;">{t}</h3><p class="small">{d}</p></div>' for n, t, d in mods)
    write("modules", f"""
<section id="modules" class="alt" data-transition="fade">
<p class="eyebrow">Sản phẩm · demo</p>
<h2>Năm module liên kết: chọn nước hoặc khoảng thời gian ở một nơi, mọi nơi đổi theo</h2>
<div class="row" style="gap:26px; align-items:flex-start;">
{mcards}
</div>
<p class="lead">Hai chế độ: Historical Atlas (nhìn lại toàn lịch sử) và Blind Replay (đứng ở một tháng, không thấy tương lai).</p>
<p class="foot">Chuyển sang app để demo: Module 1 → Module 2 và bản đồ → Blind Replay.</p>
{notes("Thời lượng 1 phút 30 (demo). Chuyển sang app. Module 1: năm lực toàn cầu theo tháng. Module 2: kênh Fed nhân với nợ ngắn hạn so với dự trữ, bấm một nước trên bản đồ để hàng của nó sáng lên. Chuyển sang chế độ Blind Replay để thấy app dừng ở tháng đang xem. Blind Replay: Thổ Nhĩ Kỳ tháng 2/2018, ba tab chuỗi thời gian, bản đồ trạng thái, giai đoạn tương tự.")}
</section>""")

    cols_ = [("Đã xong", ["Dữ liệu 12 nước × 360 tháng, dựng lại bằng script", "Nhãn EMP 3σ, đối chiếu với Laeven & Valencia",
                          "App 5 module, 13 trang, hai chế độ", "Walkthrough và mini user study 3 người"]),
             ("Đến cuối kỳ", ["Báo cáo cuối kỳ", "Đưa app lên mạng (Streamlit Community Cloud)", "Video demo 2 phút", "Buổi bảo vệ"])]
    pcols = "".join(f'<div class="card grow"><h3>{h}</h3>' + "".join(f'<p class="small">· {x}</p>' for x in xs) + "</div>" for h, xs in cols_)
    write("progress", f"""
<section id="progress" data-transition="fade">
<p class="eyebrow">Tiến độ</p>
<h2>Phần dữ liệu và app đã xong; còn báo cáo, đưa app lên mạng và bảo vệ</h2>
<div class="row" style="gap:32px; align-items:stretch;">{pcols}</div>
{notes("Thời lượng 30 giây. Lời thoại: Dữ liệu, nhãn và app năm module đã xong, kèm walkthrough và một mini user study 3 người. Đến cuối kỳ còn báo cáo cuối kỳ, đưa app lên mạng, video demo và buổi bảo vệ.")}
</section>""")

    write("m-end", f"""
<section id="m-end" class="dark" style="justify-content:center; gap:40px;">
<p class="eyebrow">Kết</p>
<p class="quote">Mỗi quyết định thiết kế bắt đầu từ câu hỏi của một trong hai người dùng.</p>
<p>App: [link] · Cảm ơn thầy cô, em xin nhận câu hỏi.</p>
{notes("Kết và chuyển sang hỏi đáp.")}
</section>""")

    mid_deck = dict(deck, title="CRISIS ATLAS · Slide giữa kỳ", order=MID, cover="m-cover",
                    createdOnFiles={"v": 1, "at": "2026-12-09T02:32:47Z"},
                    sections={"s1": {"description": "Bối cảnh và dữ liệu (rubric 1.1)", "start": "m-cover"},
                              "s2": {"description": "Hai user story (rubric 1.2)", "start": "roles"},
                              "s3": {"description": "Chọn biểu đồ, wireframe, tiền chú ý, Gestalt (rubric 1.3)", "start": "choice-us1"},
                              "s4": {"description": "Demo, tiến độ, kết", "start": "modules"}})
    (OUT / "project/deck.json").write_text(json.dumps(mid_deck, ensure_ascii=False, indent=1), encoding="utf-8")
    for p in SL.glob("*.html"):
        if p.stem not in MID:
            p.unlink()

print("ok", sorted(p.name for p in SL.iterdir()))
