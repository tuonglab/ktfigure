"""Generate the getting-started plot guide images using ktfigure's renderer.

Run after installing ktfigure: python .github/scripts/generate_plot_guide.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import numpy as np
import pandas as pd
from matplotlib import pyplot as plt

from ktfigure import PlotBlock, PlotRenderer


ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "docs" / "images"
CASES = (
    ("scatter", "temperature", "sales", None),
    ("line", "temperature", "sales", None),
    ("bar", "season", "sales", None),
    ("barh", "season", "sales", None),
    ("box", "season", "sales", None),
    ("violin", "season", "sales", None),
    ("strip", "season", "sales", None),
    ("swarm", "season", "sales", None),
    ("histogram", "sales", None, None),
    ("kde", "sales", None, None),
    ("heatmap", "season", "region", "sales"),
    ("count", "season", None, None),
    ("regression", "temperature", "sales", None),
)


def generate(output=OUTPUT):
    output.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(ROOT / "example_data.csv")
    np.random.seed(42)
    for kind, x, y, value in CASES:
        block = PlotBlock(0, 0, 640, 480)
        block.df = df
        block.plot_type, block.col_x, block.col_y, block.col_value = kind, x, y, value
        if kind == "heatmap":
            block.aesthetics["palette"] = "viridis"
        fig = PlotRenderer.render(block)
        try:
            for ax in fig.axes:
                for text in ax.texts:
                    if text.get_text().startswith("Render error:"):
                        raise RuntimeError(f"{kind}: {text.get_text()}")
            fig.savefig(output / f"plot-guide-{kind}.png", dpi=96)
        finally:
            plt.close(fig)


if __name__ == "__main__":
    generate()
