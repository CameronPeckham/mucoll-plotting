"""Plain normalized event-shape histograms for production comparisons."""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np


SERIES_STYLES = (
    {"color": "#222222", "linestyle": "-"},
    {"color": "#0072B2", "linestyle": "-"},
    {"color": "#D55E00", "linestyle": "-"},
)


def normalized_counts(counts, bins):
    """Divide each bin count by the number of finite, in-range selected events.

    Empty histograms remain zero; the input counts are never modified.
    """
    counts = np.asarray(counts, dtype=float)
    widths = np.diff(np.asarray(bins, dtype=float))
    if (counts.ndim != 1 or counts.shape != widths.shape
            or np.any(~np.isfinite(widths)) or np.any(widths <= 0)
            or np.any(~np.isfinite(counts)) or np.any(counts < 0)):
        raise ValueError("Expected nonnegative counts and finite increasing bin edges")
    total = counts.sum()
    if total == 0:
        return np.zeros_like(counts)
    return counts / total


def plot_event_shape_comparison(series, specs, config, *, title, collection, filename,
                                preview=False):
    """Render three histograms above two histograms and a shared key."""
    if not 2 <= len(series) <= len(SERIES_STYLES) or len(specs) != 5:
        raise ValueError("An event-shape grid requires two or three series and five observables")
    yscale = config.get("yscale", "linear")
    if yscale not in {"linear", "log"}:
        raise ValueError("yscale must be linear or log")
    output_path = Path(config["output_dir"]) / f"{filename}.png"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with plt.rc_context({"font.size": 11, "axes.titlesize": 14,
                         "axes.labelsize": 12, "savefig.facecolor": "white"}):
        fig = plt.figure(figsize=(18, 10))
        grid = fig.add_gridspec(2, 3, left=0.06, right=0.985, bottom=0.075,
                               top=0.94, wspace=0.26, hspace=0.32)
        try:
            for index, (name, spec) in enumerate(specs.items()):
                ax = fig.add_subplot(grid[index // 3, index % 3])
                bins = np.asarray(spec["bins"])
                for item, style in zip(series, SERIES_STYLES):
                    counts = normalized_counts(item["result"]["histograms"][name]["counts"], bins)
                    ax.stairs(counts, bins, **style)
                ax.set_title(spec["title"])
                ax.set_xlabel(spec["xlabel"])
                ax.set_ylabel("Normalized count")
                ax.set_yscale(yscale)
                if yscale == "linear":
                    ax.set_ylim(bottom=0)
                ax.set_xlim(bins[0], bins[-1])
                ax.spines[["top", "right"]].set_visible(False)
                ax.grid(False)

            key = fig.add_subplot(grid[1, 2])
            key.set_axis_off()
            handles = [
                Line2D([], [], linewidth=plt.rcParams["patch.linewidth"], label=item["label"], **style)
                for item, style in zip(series, SERIES_STYLES)
            ]
            key.legend(handles=handles, loc="center left", frameon=False,
                       fontsize=11, labelspacing=1.8, handlelength=2.5)
            if preview:
                fig.text(0.985, 0.015, "Synthetic formatting preview", ha="right",
                         fontsize=9, color="#555555")
            fig.savefig(output_path, dpi=config.get("dpi", 180))
        finally:
            plt.close(fig)
    print(f"Wrote {output_path}", flush=True)
    return output_path
