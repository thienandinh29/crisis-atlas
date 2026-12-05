from PIL import Image

from crisis_atlas.config import ROOT
from crisis_atlas.viz.stories import EXAMPLE_IMAGES, USER_STORIES, WIREFRAMES


def test_stories_match_approved_wording():
    plan = (ROOT / "plan.md").read_text(encoding="utf-8")
    assert set(USER_STORIES) == {"US1", "US2"}
    for story in USER_STORIES.values():
        assert f'"{story["text"]}"' in plan


def test_story_images_are_readable():
    for name, _ in [*WIREFRAMES.values(), *EXAMPLE_IMAGES.values()]:
        with Image.open(ROOT / "reports/figures" / name) as image:
            image.verify()
