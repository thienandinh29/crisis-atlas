"""Sinh deck slide CRISIS ATLAS (định dạng Slides type) từ dữ liệu của repo. Chạy từ thư mục repo:
    uv run python scripts/make_slide_deck.py <thư mục ra>   (ví dụ một thư mục tạm; không ghi vào repo)
Mọi con số trên slide được tính ở đây từ data/ và reports/; lời thoại theo docs/kich_ban_bao_ve_v2.md.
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
from crisis_atlas.config import PROCESSED_DIR, RAW_DIR, ROOT
from crisis_atlas.viz import data

OUT = Path(sys.argv[1])
SL = OUT / "project" / "slides"
SL.mkdir(parents=True, exist_ok=True)

INK, PAPER, PAPER2, NIGHT, CREAM = "#17202A", "#F6F4EF", "#ECE8DF", "#13202E", "#F2EEE4"
MUTED, MUTED_D, BLUE, BLUE_D, ORANGE, GHOST = "#4B5563", "#B9C6D3", "#0B5FA5", "#7DB8EE", "#B4531A", "#A7B0BA"
NAMES = {"ARG": "Argentina", "BRA": "Brazil", "CHL": "Chile", "IDN": "Indonesia", "IND": "Ấn Độ", "KOR": "Hàn Quốc",
         "MEX": "Mexico", "MYS": "Malaysia", "PHL": "Philippines", "THA": "Thái Lan", "TUR": "Thổ Nhĩ Kỳ", "ZAF": "Nam Phi"}


def vn(x, d=2, sign=False):
    s = f"{x:+.{d}f}" if sign else f"{x:.{d}f}"
    return s.replace(".", ",").replace("-", "−")


def write(sid, html):
    (SL / f"{sid}.html").write_text(html.strip() + "\n", encoding="utf-8")


def notes(text):
    return f"<aside>{escape(text)}</aside>"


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


def window_mean(z, a, b):
    return z.loc[:, a:b].mean(axis=1)


def debt(a, b):
    return pc[(pc.date >= a) & (pc.date <= b)].groupby("country").st_ext_debt_to_reserves.mean()


# ------------------------------------------------------------------ deck.json, deck.css
deck = {
    "v": 5, "createdOnFiles": {"v": 1, "at": "2026-12-06T14:44:34Z"}, "lists": "css",
    "format": {"v": 1, "shared": ["project/deck.css"]},
    "title": "CRISIS ATLAS · Slide bảo vệ",
    "order": ["cover", "quiz", "question", "fed-force", "fed-exposure", "fed-contrast", "who", "map", "evidence",
              "fingerprint", "users", "limits", "end"],
    "sections": {
        "s1": {"description": "Mở đầu: câu đố Blind Replay và câu hỏi trung tâm", "start": "cover"},
        "s2": {"description": "Ngoại lực: Fed 2017–18 (chính), 2022–23 (đối chiếu), cú sốc 10/2008", "start": "fed-force"},
        "s3": {"description": "Bằng chứng: bản đồ trạng thái, ablation, dấu vân tay", "start": "map"},
        "s4": {"description": "Người dùng, giới hạn và kết", "start": "users"},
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
.card h3 {{ font-size:32px; }}
.card .small {{ color:var(--muted); }}
.bars {{ display:flex; flex-direction:column; gap:10px; }}
.bar-row {{ display:grid; grid-template-columns:260px 1fr 330px; gap:20px; align-items:center; }}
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
.quote {{ font-family:'Be Vietnam Pro', Georgia, serif; font-size:56px; font-weight:600; line-height:1.2; color:var(--cream); }}
.todo {{ color:var(--orange); font-weight:600; }}
.reveal {{ animation:rise 600ms ease-out both; }}
@keyframes rise {{ from {{ opacity:0; transform:translateY(24px); }} to {{ opacity:1; transform:translateY(0); }} }}
"""
(OUT / "project/deck.css").write_text(css.strip() + "\n", encoding="utf-8")

# ------------------------------------------------------------------ 1 cover
write("cover", f"""
<section id="cover" class="dark" data-transition="fade" style="justify-content:center;">
<p class="eyebrow">Đồ án môn Trực quan hóa dữ liệu</p>
<h1>CRISIS ATLAS</h1>
<p class="lead">Hình học của khủng hoảng: ngoại lực và hành trình của 12 nền kinh tế mới nổi trước các đợt áp lực ngoại hối, 1995–2024</p>
<p>[Họ và tên] · [Mã sinh viên] · GVHD: [Tên giảng viên] · [Ngày bảo vệ]</p>
{notes("Chào hội đồng. Đi thẳng vào câu đố, không giới thiệu dài.")}
</section>""")

# ------------------------------------------------------------------ 2 quiz
write("quiz", f"""
<section id="quiz" class="dark" data-transition="fade" style="justify-content:center; gap:40px;">
<p class="eyebrow">Câu đố · Blind Replay</p>
<p class="quote">Một nước. Một tháng. Mọi dữ liệu sau tháng này đã bị che.</p>
<p class="lead">Trong 12 tháng tới, nước này có chịu áp lực ngoại hối nghiêm trọng (EMP vượt ngưỡng 3σ) không?</p>
<p>Chuyển sang app, trang Blind Replay: Thổ Nhĩ Kỳ, tháng 02/2018, đặt sẵn. Hỏi hội đồng đoán và mức tự tin, rồi bấm “Mở kết quả”.</p>
{notes("Lời thoại: Trước khi tôi giải thích gì, mời thầy cô chơi thử. Đây là một nước, một tháng, và mọi dữ liệu sau tháng này đã bị che. Câu hỏi: trong 12 tháng tới nước này có chịu áp lực ngoại hối nghiêm trọng không? (đợi hội đồng trả lời, hỏi mức tự tin) Tôi mở kết quả. Sau đó: Cách này buộc ta nhìn như người ở thời điểm đó, không như người đã biết kết cục. Thời lượng 1 phút.")}
</section>""")

# ------------------------------------------------------------------ 3 question
mods = [("1", "Global Force Spectrum", "5 lực toàn cầu theo tháng"), ("2", "Exposure Matrix", "lực × phơi nhiễm của từng nước"),
        ("3", "Economic State Space", "bản đồ trạng thái và Lift"), ("4", "Crisis Fingerprint", "các làn sóng giống hay khác"),
        ("5", "Blind Replay", "nhìn như người ở thời điểm đó")]
cards = "\n".join(f'<div class="card grow"><p class="eyebrow">Module {n}</p><h3>{t}</h3><p class="small">{d}</p></div>' for n, t, d in mods)
write("question", f"""
<section id="question" data-transition="fade">
<p class="eyebrow">Câu hỏi trung tâm</p>
<h2>Trước khi sụp đổ, các nền kinh tế đã ở đâu, và ngoại lực đẩy chúng tới đó như thế nào?</h2>
<p class="lead">12 nền kinh tế mới nổi × 1995–2024 × theo tháng. Mô tả, không dự báo.</p>
<div class="row" style="gap:24px;">
{cards}
</div>
<p class="foot">Nhãn: chỉ số áp lực ngoại hối (EMP) vượt ngưỡng 3σ của từng nước, ngưỡng chốt trên 1995–2005; 2σ chỉ để phân tích độ nhạy.</p>
{notes("Nêu câu hỏi trung tâm và năm module. Nhấn: đây là công cụ mô tả, không dự báo. Không dừng lâu ở slide này.")}
</section>""")

# ------------------------------------------------------------------ 4 fed-force (Module 1 line)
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
<p class="eyebrow">Module 1 · Global Force Spectrum</p>
<h2>Năm 2017–18, lực Fed nhỏ: dải gần như không thấy</h2>
<div class="row">
<div class="stat"><p>6/2017 → 8/2018</p><p class="big orange">{vn(ff['2017-06'].iloc[0])}% → {vn(ff['2018-08'].iloc[0])}%</p></div>
<div class="stat"><p>3/2022 → 7/2023</p><p class="big">{vn(ff['2022-03'].iloc[0])}% → {vn(ff['2023-07'].iloc[0])}%</p></div>
</div>
<div class="chart" style="width:{W}px; height:{H + 44}px;">
{svg}
{years}{lab}
</div>
<p class="foot">Đường: z-score của thay đổi 12 tháng của lãi suất Fed funds (Module 1). Nguồn: FRED; data/processed/force_spectrum.csv.</p>
{notes(f"Lời thoại: Đây là năm lực toàn cầu trong 30 năm, vẽ theo z-score của thay đổi 12 tháng. Lấy lãi suất Fed. Từ 6/2017 đến 8/2018, Fed chỉ nâng lãi suất từ {vn(ff['2017-06'].iloc[0])}% lên {vn(ff['2018-08'].iloc[0])}%. Trên Module 1 dải này rất nhạt, z cao nhất khoảng {vn(z18)}, trong khi đợt 2022–23 lên tới {vn(z22)}. Demo: mở Module 1 trong app.")}
</section>""")


# ------------------------------------------------------------------ 5, 6 bars
def bars(zmean, dmean, tags, scale, default=None):
    order = zmean.sort_values(ascending=False).index
    rows = []
    for c in order:
        hot = c in tags
        w = max(zmean[c], 0) / scale * 100
        tag = tags.get(c, default(c) if default else f"nợ NH/dự trữ {dmean[c]:.0f}%")
        rows.append(f'<div class="bar-row"><p class="name">{NAMES[c]}</p>'
                    f'<div class="track"><div class="fill{" hot" if hot else ""}" style="width:{w:.1f}%;"></div></div>'
                    f'<p class="tag{" hot" if hot else ""}">{tag}</p></div>')
    return '<div class="bars">' + "\n".join(rows) + "</div>"


SCALE = 2.6
m18, d18 = window_mean(zfed, "2017-06", "2018-08"), debt("2017-06", "2018-08")
assert set(m18.sort_values(ascending=False).index[:2]) == {"ARG", "TUR"}
assert {("ARG", "2018-08", 3.0), ("TUR", "2018-08", 3.0), ("ZAF", "2018-08", 2.0)} <= onsets
tags18 = {"ARG": f"3σ, 8/2018 · nợ NH {d18['ARG']:.0f}%", "TUR": f"3σ, 8/2018 · nợ NH {d18['TUR']:.0f}%",
          "ZAF": f"2σ, 8/2018 · nợ NH {d18['ZAF']:.0f}%"}
write("fed-exposure", f"""
<section id="fed-exposure" class="alt" data-transition="fade" style="gap:24px;">
<p class="eyebrow">Module 2 · Exposure Matrix, tab Fed × nợ ngắn hạn/dự trữ</p>
<h2>Lực nhỏ, nhưng không chia đều: Argentina và Thổ Nhĩ Kỳ hứng nhiều nhất</h2>
{bars(m18, d18, tags18, SCALE)}
<p class="foot">Thanh: z trung bình của lực Fed hiệu dụng, 6/2017–8/2018. Nhãn cam: khởi phát đợt áp lực ngoại hối. Mô tả, không phải nhân quả.</p>
{notes(f"Lời thoại: Lực nhỏ, nhưng không chia đều. Ở mọi tháng Fed tăng lãi suất trong giai đoạn này, hai hàng đậm nhất là Argentina và Thổ Nhĩ Kỳ, hai nước có nợ ngắn hạn so với dự trữ cao nhất: trung bình {d18['ARG']:.0f}% và {d18['TUR']:.0f}%, so với {d18['BRA']:.0f}% của Brazil. Tháng 8/2018, cả hai cùng khởi phát một đợt áp lực ngoại hối 3σ. Nam Phi, đứng thứ ba, vượt ngưỡng 2σ cùng tháng. Hàn Quốc, Philippines và Brazil ở cuối bảng và không có đợt nào. Thổ Nhĩ Kỳ cũng chính là câu đố lúc nãy. Demo: Module 2, khoảng 2017-06 đến 2018-12, tab Fed.")}
</section>""")

m22, d22 = window_mean(zfed, "2022-03", "2023-07"), debt("2022-03", "2023-07")
on22 = sorted((c, m) for c, m, k in onsets if k == 3.0 and "2022-03" <= m <= "2024-12")
assert on22 == [("ARG", "2023-12"), ("CHL", "2022-06")]
tags22 = {"CHL": "3σ, 6/2022", "ARG": "3σ, 12/2023"}
write("fed-contrast", f"""
<section id="fed-contrast" data-transition="fade" style="gap:24px;">
<p class="eyebrow">Đối chiếu · 3/2022–7/2023</p>
<h2>Lực lớn nhất 30 năm, cùng thứ tự phơi nhiễm, nhưng chỉ hai đợt 3σ</h2>
{bars(m22, d22, tags22, SCALE)}
<p class="foot">Cùng thang với slide trước. Thổ Nhĩ Kỳ đứng đầu nhưng không có đợt 3σ trong giai đoạn này. Lực lớn không tự kéo theo đổ vỡ.</p>
{notes(f"Lời thoại: Để đối chiếu, năm 2022–23 Fed nâng lãi suất từ {vn(ff['2022-03'].iloc[0])}% lên {vn(ff['2023-07'].iloc[0])}%, mạnh nhất trong 30 năm. Thứ tự phơi nhiễm gần như giữ nguyên: Thổ Nhĩ Kỳ, Argentina, Nam Phi, Chile. Nhưng ở ngưỡng 3σ chỉ có Chile (6/2022) và Argentina (12/2023, trùng đợt phá giá trong nước sau bầu cử) khởi phát. Lực lớn không tự kéo theo đổ vỡ. Tôi trình bày đây là trùng khớp mô tả, không phải quan hệ nhân quả: năm 2018 cả hai nước còn có vấn đề trong nước. Tôi cũng không dùng ví dụ Fed 2013, vì chuỗi lãi suất Fed phẳng năm đó.")}
</section>""")

# ------------------------------------------------------------------ 7 who (10/2008, VIX)
v08 = zvix.loc[:, "2008-10-01"]
on08 = sorted(c for c, m, k in onsets if k == 3.0 and m == "2008-10")
assert len(on08) == 6
tags08 = {c: "khởi phát 3σ, 10/2008" for c in on08}
write("who", f"""
<section id="who" class="alt" data-transition="fade" style="gap:24px;">
<p class="eyebrow">Module 2 · tab VIX × mở cửa tài khoản vốn, tháng 10/2008</p>
<h2>Cùng một cú sốc, không đập đều: 6 nước khởi phát trong một tháng</h2>
{bars(v08, None, tags08, max(v08.max(), 0.01) * 1.05, default=lambda c: f'z {vn(v08[c])}')}
<p class="foot">Thanh: z của lực VIX hiệu dụng tháng 10/2008 (mỗi lực chỉ nhân với một biến phơi nhiễm). Thanh không đánh dấu: không khởi phát trong tháng.</p>
{notes("Lời thoại: Cùng một cú sốc toàn cầu không đập đều lên mọi nước. Mỗi lực chỉ nhân với một biến phơi nhiễm; ở tab VIX thì nhân với độ mở cửa vốn. Tháng 10/2008: bản đồ đánh dấu đúng 6 nước khởi phát trong tháng. Chuyển sang tab giá dầu: nước nhập khẩu và nước xuất khẩu nhiên liệu ngược màu nhau. Demo: bấm một nước trên bản đồ để hàng của nó sáng lên ở heatmap.")}
</section>""")
# ------------------------------------------------------------------ 8 map (PCA)
pca = (ROOT / "reports/pca_summary.md").read_text(encoding="utf-8")
pc12 = float(re.search(r"PC1\+PC2 = ([\d.]+)%", pca).group(1))
trust = float(re.search(r"\*\*(0\.\d+)\*\* \(1 là hoàn hảo\)", pca).group(1))
summ = pd.read_csv(ROOT / "reports/ablation_summary.csv", encoding="utf-8-sig")
main = summ[(summ.label == "3s") & (~summ.strict) & (summ.rule == "onset")]
auc_h = float(main[(main.space == "D") & (main["mode"] == "historical")].iloc[0].auc)
auc_b = float(main[(main.space == "D") & (main["mode"] == "blind")].iloc[0].auc)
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
<p class="eyebrow">Module 3 · Economic State Space</p>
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
{notes(f"Lời thoại: Mỗi nước ở mỗi tháng là một điểm. Bản đồ 2D giữ {vn(pc12, 1)}% phương sai và có độ tin cậy {vn(trust)}. Tháng tiền khủng hoảng chồng lên tháng bình thường. Giá trị của bản đồ là quỹ đạo và giai đoạn tương tự, không phải một vùng nguy hiểm tách bạch. Demo: Module 3, chọn một nước để thấy quỹ đạo.")}
</section>""")

# ------------------------------------------------------------------ 9 evidence (forest)
b = pd.read_csv(ROOT / "reports/ablation_bootstrap.csv", encoding="utf-8-sig")
b = b[(b.label == "3s") & (~b.strict) & (b.rule == "onset")]
rows = []
for mode in ("historical", "blind"):
    for pair in ("C − B", "D − B", "D − C"):
        for cl in ("ep_cluster", "wave_cluster"):
            r = b[(b["mode"] == mode) & (b.pair == pair) & (b.cluster == cl)]
            if len(r):
                rows.append((mode, pair, cl, r.iloc[0]))
FW, rowh = 1000, 46
FH = rowh * len(rows)
vmin, vmax = -0.8, 1.0


def fx(v):
    return (v - vmin) / (vmax - vmin) * FW


parts = [f'<line x1="{fx(0):.1f}" y1="0" x2="{fx(0):.1f}" y2="{FH}" stroke="{INK}" stroke-width="2" stroke-dasharray="6 6"/>']
labels = []
for i, (mode, pair, cl, r) in enumerate(rows):
    y = i * rowh + rowh / 2
    pos = r.ci_lo > 0
    col = ORANGE if pos else "#8A94A0"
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
<p class="eyebrow">Ablation B / C / D · Neighborhood Lift, 3σ</p>
<h2>Ngoại lực tách tốt hơn chỉ báo nội tại khi dùng toàn lịch sử; blind thì chưa</h2>
<div class="row" style="gap:24px; align-items:flex-start;">
<div class="chart" style="width:560px; height:{FH}px;">{lab_rows}</div>
<div class="col" style="gap:8px;">
{svgf}
<div class="chart" style="width:{FW}px; height:36px;">{"".join(f'<p style="left:{fx(v) - 40:.0f}px; top:0px; width:80px; text-align:center;">{vn(v, 1) if v else "0"}</p>' for v in (-0.5, 0.0, 0.5, 1.0))}</div>
</div>
</div>
<p class="foot">B: chỉ báo nội tại; C: ngoại lực hiệu dụng; D: kết hợp. Chấm: chênh lệch; thanh: khoảng bootstrap 95% theo cụm. Cam: cận dưới trên 0.</p>
{notes(f"Lời thoại: Khi dùng toàn lịch sử, Neighborhood Lift cho chênh lệch C − B là {vn(cb.diff_point, 2, True)}, với khoảng bootstrap theo cụm đợt từ {vn(cb.ci_lo, 2, True)} đến {vn(cb.ci_hi, 2, True)}. Khoảng theo cụm làn sóng cũng nằm trên 0. D − B có cận dưới {vn(db[db.cluster == 'ep_cluster'].iloc[0].ci_lo, 4, True)} theo cụm đợt và {vn(db[db.cluster == 'wave_cluster'].iloc[0].ci_lo, 4, True)} theo cụm làn sóng. Hiệu Lift của D chỉ +0,01 và hiệu của B là −0,26. Ở chế độ blind, các khoảng trong hình đều chứa 0. Chỉ vào forest plot.")}
</section>""")

# ------------------------------------------------------------------ 10 fingerprint (nặng vs chỉ 2σ)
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
<p class="eyebrow">Module 4 · Crisis Fingerprint, chế độ “Nặng vs chỉ vượt 2σ”</p>
<h2>1997 tích tụ dần ở cả đợt nặng lẫn đợt nhẹ; 2020 ập đến không báo trước</h2>
<div class="row" style="gap:48px;">
{"".join(cols)}
</div>
<p class="foot">Nét liền: đợt nặng (3σ); nét đứt xanh: đợt chỉ vượt 2σ, hai nhóm không chung đợt. Trục ngang −24…+12 tháng quanh khởi phát.</p>
{notes(f"Lời thoại: Mỗi ô là một làn sóng, cùng thang đo, từ 24 tháng trước đến 12 tháng sau khởi phát. Nhãn chính là 3σ; tôi so đợt nặng với các đợt chỉ vượt 2σ, hai nhóm không chung đợt nào, nên hai đường trùng nhau mới là bằng chứng. 1997: cả hai nhóm tích tụ {vn(bt['nang'].loc['1997', 'tang_xa_den_gan'], 2, True)} từ xa đến gần. 2020: không có tích tụ ở cả hai nhóm, khủng hoảng ập đến cùng lúc với cú sốc. Các ô 1 đến 2 đợt không phải mẫu hình chung. Demo: trang 4, chọn Nặng vs chỉ vượt 2σ.")}
</section>""")

# ------------------------------------------------------------------ 11 users
write("users", f"""
<section id="users" class="alt" data-transition="fade">
<p class="eyebrow">Mini user study · 2 × 2, 8 người</p>
<h2>Người dùng có đọc đúng hơn với CRISIS ATLAS không?</h2>
<table>
<tr><th style="width:34%;">Nhiệm vụ</th><th style="width:22%;">Chỉ số</th><th style="width:22%;">CRISIS ATLAS</th><th style="width:22%;">Baseline</th></tr>
<tr><td>US2 · bất ổn trong 12 tháng tới?</td><td>tỷ lệ đúng</td><td>[__%]</td><td>[__%]</td></tr>
<tr><td>US2</td><td>thời gian trung vị</td><td>[__ giây]</td><td>[__ giây]</td></tr>
<tr><td>US1 · 3 nước chịu lực lớn nhất</td><td>số nước đúng / 3</td><td>[__]</td><td>[__]</td></tr>
<tr><td>Cả hai</td><td>độ tự tin trung bình (1–5)</td><td>[__]</td><td>[__]</td></tr>
</table>
<p class="lead">“[Trích một ý kiến của người tham gia]”</p>
<p class="foot">Chỉ mô tả, không kiểm định ý nghĩa thống kê. Số liệu điền sau khi chạy study (trang “Đáp ứng User Stories” tự tổng hợp).</p>
{notes("CẦN ĐIỀN sau user study. Nêu: 8 người, hai giao diện, hai loại nhiệm vụ (US2 phán đoán Blind Replay, US1 3 nước chịu ngoại lực lớn nhất); độ chính xác, thời gian, độ tự tin; một hai ý kiến trích. Với 8 người tôi chỉ mô tả, không tuyên bố ý nghĩa thống kê. Nếu giao diện mới không hơn: nói thẳng và nêu lý do. Thời lượng 1 phút 30.")}
</section>""")

# ------------------------------------------------------------------ 12 limits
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
<p>Ngoài ra: 32 đợt 3σ, dồn ở 1997 và 2008; Blind Replay là giả thời gian thực (không có dữ liệu theo phiên bản công bố); đối chiếu Laeven & Valencia chỉ ở mức mô tả.</p>
{notes("Lời thoại: Đây là mô tả, không phải dự báo. Hạn chế chính: chỉ 32 đợt 3σ, dồn ở 1997 và 2008, và 14 đợt nằm ngoài mọi làn sóng đã định nghĩa; đối chiếu nhãn với Laeven và Valencia 2018 chỉ ở mức mô tả; Blind Replay là giả thời gian thực. Có bảy hướng tôi cố ý không làm thêm để không đổi kết quả sau khi đã xem số liệu. Bước tiếp theo là dự báo ngoài mẫu và một baseline mạnh hơn.")}
</section>""")

# ------------------------------------------------------------------ 13 end
write("end", f"""
<section id="end" class="dark" style="justify-content:center; gap:40px;">
<p class="eyebrow">Kết</p>
<p class="quote">Ngoại lực không đập đều. Cùng một cú sốc, nước phơi nhiễm cao hứng nhiều hơn, nhưng lực lớn không tự kéo theo đổ vỡ.</p>
<p class="lead">Bước tiếp theo: dự báo ngoài mẫu với dữ liệu theo phiên bản công bố, và một baseline mạnh hơn.</p>
<p>App: [link Streamlit] · Mã nguồn: [link repo, sau user study] · Cảm ơn thầy cô, em xin nhận câu hỏi.</p>
{notes("Kết và chuyển sang hỏi đáp. Bảng câu hỏi dự kiến nằm ở docs/kich_ban_bao_ve_v2.md mục 4.")}
</section>""")

print("ok", sorted(p.name for p in SL.iterdir()))
