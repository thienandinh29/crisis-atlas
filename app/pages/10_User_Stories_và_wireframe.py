import pandas as pd
import streamlit as st

from crisis_atlas.config import ROOT
from crisis_atlas.viz import stories

st.set_page_config(page_title="User Stories & wireframe", layout="wide")
st.title("User Stories & wireframe")
figures = ROOT / "reports/figures"
tabs = st.tabs([f"{key} · {story['level']}" for key, story in stories.USER_STORIES.items()])
for tab, (key, story) in zip(tabs, stories.USER_STORIES.items(), strict=True):
    with tab:
        st.markdown(f"> {story['text']}")
        name, caption = stories.WIREFRAMES[key]
        st.image(str(figures / name), caption=caption)
        st.table(pd.DataFrame(stories.CHART_CHOICES[key], columns=stories.CHOICE_COLUMNS))

st.header("Thuộc tính tiền chú ý")
st.table(pd.DataFrame(stories.PREATTENTIVE, columns=stories.PREATTENTIVE_COLUMNS))
st.header("Nguyên lý Gestalt")
st.table(pd.DataFrame(stories.GESTALT, columns=stories.GESTALT_COLUMNS))
st.subheader("Ví dụ trong giao diện")
for name, caption in stories.EXAMPLE_IMAGES.values():
    st.image(str(figures / name), caption=caption)
