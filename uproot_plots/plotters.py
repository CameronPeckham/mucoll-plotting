"""Matplotlib helpers for rendering histogram grids to PNG files."""

import os
from math import ceil
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def plot_histogram_grid(
    histogram,
    label,
    specs,
    names,
    output_dir,
    filename,
):
    """Render one collection's histograms in a shared grid."""
    n_plots = len(names)
    n_cols = min(4, n_plots)
    n_rows = ceil(n_plots / n_cols)

    fig, axes = plt.subplots(
        n_rows,
        n_cols,
        figsize=(5 * n_cols, 3.8 * n_rows),
        layout="constrained",
        squeeze=False,
    )
    axes = axes.ravel()

    for ax, name in zip(axes, names):
        spec = specs[name]

        counts = histogram[name]["counts"]
        ax.stairs(counts, spec["bins"], label=label)
        ax.set_title(spec["title"])
        ax.set_xlabel(spec["xlabel"])
        ax.set_ylabel(spec["ylabel"])
        ax.set_xscale(spec.get("xscale", "linear"))
        ax.set_yscale(spec.get("yscale", "linear"))
        ax.legend(frameon=False)

    for ax in axes[n_plots:]:
        ax.set_visible(False)

    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, f"{filename}.png")
    fig.savefig(output_path, dpi=300)
    plt.close(fig)
    print(f"Wrote {output_path}", flush=True)


def plot_overlay_histogram_grid(
    histograms,
    specs,
    names,
    output_dir,
    filename,
):
    """Overlay several collections on each histogram in a shared grid."""
    n_plots = len(names)
    n_cols = min(4, n_plots)
    n_rows = ceil(n_plots / n_cols)

    fig, axes = plt.subplots(
        n_rows,
        n_cols,
        figsize=(5 * n_cols, 3.8 * n_rows),
        layout="constrained",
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
        if "xlim" in spec:
            ax.set_xlim(*spec["xlim"])
        ax.legend(frameon=False)

    for ax in axes[n_plots:]:
        ax.set_visible(False)

    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, f"{filename}.png")
    fig.savefig(output_path, dpi=300)
    plt.close(fig)
    print(f"Wrote {output_path}", flush=True)
