"""Cắt các ví dụ thị giác từ ảnh chụp giao diện ở độ phân giải gốc."""
from PIL import Image

from crisis_atlas.config import ROOT
from crisis_atlas.viz.stories import EXAMPLE_IMAGES

FIGURES = ROOT / "reports/figures"
CROPS = {
    "color_intensity": ("item1_m1_light.jpg", (240, 172, 745, 432)),
    "outline_figure_ground": ("item6_map_2008-10_light.jpg", (235, 35, 745, 275)),
    "shape_similarity": ("item1_m3_light.jpg", (230, 35, 745, 360)),
    "proximity": ("item2_m4_labels_light.jpg", (595, 232, 725, 400)),
    "enclosure": ("item1_m1_light.jpg", (345, 172, 545, 432)),
    "continuity": ("item2_m5_labels_light.jpg", (245, 90, 715, 330)),
}

if __name__ == "__main__":
    for key, (source, box) in CROPS.items():
        with Image.open(FIGURES / source) as image:
            image.crop(box).save(FIGURES / EXAMPLE_IMAGES[key][0])
