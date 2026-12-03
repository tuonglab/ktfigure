"""Verify that the illustrated guide and its renderer stay in sync."""

from html.parser import HTMLParser
from pathlib import Path
import runpy

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
GUIDE = runpy.run_path(str(ROOT / ".github/scripts/generate_plot_guide.py"))


class GuideImages(HTMLParser):
    def __init__(self):
        super().__init__()
        self.images = {}
        self.caption = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "img" and attrs.get("src", "").startswith("images/plot-guide-"):
            self.caption = []
            self.images[attrs["src"]] = (attrs, self.caption)

    def handle_data(self, data):
        if self.caption is not None:
            self.caption.append(data)

    def handle_endtag(self, tag):
        if tag == "figure":
            self.caption = None


def test_guide_images_and_mappings():
    parser = GuideImages()
    parser.feed((ROOT / "docs/getting-started.html").read_text())
    assert len(parser.images) == len(GUIDE["CASES"]) == 13
    for kind, x, y, value in GUIDE["CASES"]:
        src = f"images/plot-guide-{kind}.png"
        attrs, parts = parser.images[src]
        caption = "".join(parts)
        assert attrs["alt"]
        assert f"X = {x}" in caption
        assert f"Y = {y or '—'}" in caption
        if value:
            assert f"Heatmap value = {value}" in caption
            assert "viridis" in caption
        with Image.open(ROOT / "docs" / src) as image:
            assert image.size == (640, 480)
            image.verify()


def test_generate_every_plot_without_render_errors(tmp_path):
    GUIDE["generate"](tmp_path)
    assert {path.name for path in tmp_path.iterdir()} == {
        f"plot-guide-{kind}.png" for kind, *_ in GUIDE["CASES"]
    }
