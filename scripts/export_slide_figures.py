"""Xuất biểu đồ thật của app làm ảnh cho slide (deck giữa kỳ), không cần kaleido.

1. uv run python scripts/export_slide_figures.py <thư mục ra>
   Dựng 8 biểu đồ bằng chính hàm của app, phóng chữ 1,5 lần để đọc được khi chiếu, ghi <tên>.json, plotly.min.js và index.html.
2. python scripts/slide_figure_server.py 8791 <thư mục ra>, rồi mở http://localhost:8791 bằng trình duyệt:
   trang tự vẽ từng biểu đồ và gửi PNG 2400×1350 về máy chủ, máy chủ ghi <tên>.png vào thư mục ra.
3. Tải các PNG lên deck; đường dẫn ảnh nằm ở BLOBS_MID trong scripts/make_slide_deck.py.
"""
import json
import sys
from pathlib import Path

import pandas as pd
import plotly
from plotly.offline import get_plotlyjs

from crisis_atlas.analysis import fingerprint as fp
from crisis_atlas.analysis import replay as rp
from crisis_atlas.config import settings
from crisis_atlas.viz import data, figures
from crisis_atlas.viz import map as vmap
from crisis_atlas.viz import replay as vr
from crisis_atlas.viz.dist_fig import lift_over_k_fig
from crisis_atlas.viz.fingerprint import severity_fig
from crisis_atlas.viz.worldmap import choropleth_fig

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
names = data.country_names()
panel = data.load_panel()
eps3 = data.load_episodes(3.0)
figs = {}

# Module 1: toàn bộ 1995–2024
spec = data.load_spectrum()
onsets = data.onset_counts(eps3, pd.DatetimeIndex(spec["date"]))
figs["m1_spectrum"] = figures.force_spectrum_fig(spec, onsets, None)

# Module 2: kênh Fed và kênh VIX, toàn lịch sử, Thổ Nhĩ Kỳ được chọn
for ch, key in (("fed_rate", "m2_fed"), ("risk_aversion", "m2_vix")):
    z, raw, expo = data.exposure_matrix(panel, ch)
    figs[key] = figures.exposure_fig(z, raw, expo, eps3, names, data.CHANNEL_UNITS[ch], None, "TUR")

# Bản đồ tháng 10/2008, kênh VIX
z, raw, expo = data.exposure_matrix(panel, "risk_aversion")
t = pd.Timestamp("2008-10-01")
on = sorted(eps3[eps3.onset == t].country)
figs["map_2008"] = choropleth_fig(z[t], names, "2008-10", "z-score", None, on, None)

# Module 3: bản đồ trạng thái theo pha, quỹ đạo Thổ Nhĩ Kỳ tới 2018-02 (historical)
ss, loadings, meta = data.load_state_space("historical", False), data.load_loadings("historical", False), data.load_pca_meta()
full = (ss.date.min(), ss.date.max())
figs["m3_state"] = vmap.state_space_fig(ss, loadings, meta["historical"]["explained"], "phase", full, "TUR",
                                        pd.Timestamp("2018-02-01"), 24, True, full)
sc = ss[(ss.country == "TUR")]
figs["m3_liftk"] = lift_over_k_fig(sc, pd.Timestamp("2018-02-01"), settings()["lift"]["min_neighbors"])

# Module 4: nặng vs chỉ vượt 2σ
ep_all = pd.read_csv(data.ROOT / "reports" / "emp_episodes.csv", parse_dates=["onset", "end", "peak_month"])
ep_all = ep_all[ep_all.country.isin(data.core_countries())]
win = fp.severity_windows(fp.build_metric_frame(), ep_all)
figs["m4_severity"] = severity_fig(win, "pressure", list(settings()["waves"]) + ["none"], "Áp lực ngoại lực hiệu dụng (z)", False)

# Module 5: Blind Replay, Thổ Nhĩ Kỳ 2018-02, tab Chuỗi thời gian
rd = rp.load_replay_data()
i = rp.row_index(rd, "TUR", "2018-02")
figs["m5_series"] = vr.series_fig(rp.history(rd, i), False)

W, H, FS = 1200, 675, 1.5  # khung xuất; FS: phóng chữ để đọc được khi chiếu


def bump(o, in_font=False):
    if isinstance(o, dict):
        for key, v in list(o.items()):
            if key == "size" and in_font and isinstance(v, (int, float)):
                o[key] = round(v * FS, 1)
            else:
                bump(v, in_font or "font" in key)
    elif isinstance(o, list):
        for v in o:
            bump(v, in_font)


for k, f in figs.items():
    j = f.to_plotly_json()
    j["layout"].setdefault("font", {}).setdefault("size", 12)
    bump(j)
    j["layout"]["width"], j["layout"]["height"] = W, H
    (out / f"{k}.json").write_text(plotly.io.to_json(j), encoding="utf-8")
(out / "plotly.min.js").write_text(get_plotlyjs(), encoding="utf-8")
names_js = json.dumps(list(figs))
(out / "index.html").write_text(f"""<!doctype html><html><head><meta charset="utf-8"><script src="plotly.min.js"></script></head>
<body><div id="g" style="width:1200px;height:675px"></div><pre id="log"></pre><script>
(async () => {{
  const log = m => document.getElementById('log').textContent += m + "\\n";
  for (const n of {names_js}) {{
    const fig = await (await fetch(n + '.json')).json();
    await Plotly.newPlot('g', fig.data, fig.layout, {{staticPlot: true}});
    const url = await Plotly.toImage('g', {{format: 'png', width: 1200, height: 675, scale: 2}});
    const r = await fetch('/save?name=' + n, {{method: 'POST', body: url}});
    log(n + ' ' + r.status);
  }}
  log('DONE');
}})();
</script></body></html>""", encoding="utf-8")
print("plotly", plotly.__version__, list(figs))
