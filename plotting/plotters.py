import os
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
import numpy as np


def _ensure_output_dir(output_dir):
    os.makedirs(output_dir, exist_ok=True)
    return output_dir


def _subplot_grid(n_plots):
    if n_plots <= 3:
        return 1, n_plots
    if n_plots == 4:
        return 2, 2
    return int(np.ceil(n_plots / 3)), 3


def plot_overlay_histogram_grid(
    histograms,
    specs,
    names,
    output_dir,
    filename,
):
    output_dir = _ensure_output_dir(output_dir)
    n_plots = len(names)
    n_rows, n_cols = _subplot_grid(n_plots)

    fig, axes = plt.subplots(
        n_rows,
        n_cols,
        figsize=(5.0 * n_cols, 3.8 * n_rows),
        squeeze=False,
    )
    axes = axes.ravel()

    for ax, name in zip(axes, names):
        spec = specs[name]

        for label, collection_histograms in histograms.items():
            counts = collection_histograms[name]["counts"]
            ax.stairs(counts, spec["bins"], label=label)

        ax.set_title(spec["title"])
        ax.set_xlabel(spec["xlabel"])
        ax.set_ylabel(spec["ylabel"])
        ax.set_xscale(spec.get("xscale", "linear"))
        ax.set_yscale(spec.get("yscale", "linear"))
        ax.legend(frameon=False)

    for ax in axes[n_plots:]:
        ax.set_visible(False)

    fig.tight_layout()

    png_path = os.path.join(output_dir, f"{filename}.png")

    fig.savefig(png_path, dpi=300)
    plt.close(fig)
