import os
import matplotlib.pyplot as plt
import numpy as np


def _ensure_output_dirs(output_dir):
    pdf_dir = os.path.join(output_dir, "pdf")
    png_dir = os.path.join(output_dir, "png")
    os.makedirs(pdf_dir, exist_ok=True)
    os.makedirs(png_dir, exist_ok=True)
    return pdf_dir, png_dir


def _subplot_grid(n_plots):
    if n_plots < 1:
        raise ValueError("At least one plot is required")
    if n_plots <= 3:
        return 1, n_plots
    if n_plots == 4:
        return 2, 2
    return int(np.ceil(n_plots / 3)), 3


def plot_histogram(
    values,
    bins,
    output_dir,
    filename,
    title,
    xlabel,
    ylabel="Events",
    yscale="linear",
):
    """Plot and save a single histogram as both PDF and PNG."""
    pdf_dir, png_dir = _ensure_output_dirs(output_dir)

    fig, ax = plt.subplots()
    ax.hist(values, bins=bins, histtype="step")
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_yscale(yscale)
    fig.tight_layout()

    pdf_path = os.path.join(pdf_dir, f"{filename}.pdf")
    png_path = os.path.join(png_dir, f"{filename}.png")

    fig.savefig(pdf_path)
    fig.savefig(png_path, dpi=300)
    plt.close(fig)


def plot_overlay_histogram_counts_grid(
    plots,
    labels,
    output_dir,
    filename,
):
    """Plot and save a grid of overlaid histograms from precomputed bin counts."""
    pdf_dir, png_dir = _ensure_output_dirs(output_dir)
    n_plots = len(plots)
    n_rows, n_cols = _subplot_grid(n_plots)

    fig, axes = plt.subplots(
        n_rows,
        n_cols,
        figsize=(5.0 * n_cols, 3.8 * n_rows),
        squeeze=False,
    )
    axes = axes.ravel()

    for ax, plot in zip(axes, plots):
        for counts, label in zip(plot["counts_list"], labels):
            ax.stairs(counts, plot["bins"], label=label)

        ax.set_title(plot.get("title", ""))
        ax.set_xlabel(plot["xlabel"])
        ax.set_ylabel(plot.get("ylabel", "Events"))
        ax.set_yscale(plot.get("yscale", "linear"))
        ax.legend(frameon=False)

    for ax in axes[n_plots:]:
        ax.set_visible(False)

    fig.tight_layout()

    pdf_path = os.path.join(pdf_dir, f"{filename}.pdf")
    png_path = os.path.join(png_dir, f"{filename}.png")

    fig.savefig(pdf_path)
    fig.savefig(png_path, dpi=300)
    plt.close(fig)


def plot_overlay_histogram_counts(
    counts_list,
    labels,
    bins,
    output_dir,
    filename,
    title,
    xlabel,
    ylabel="Events",
    yscale="linear",
):
    """Plot and save overlaid histograms from precomputed bin counts."""
    pdf_dir, png_dir = _ensure_output_dirs(output_dir)

    fig, ax = plt.subplots()

    for counts, label in zip(counts_list, labels):
        ax.stairs(counts, bins, label=label)

    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_yscale(yscale)
    ax.legend(frameon=False)
    fig.tight_layout()

    pdf_path = os.path.join(pdf_dir, f"{filename}.pdf")
    png_path = os.path.join(png_dir, f"{filename}.png")

    fig.savefig(pdf_path)
    fig.savefig(png_path, dpi=300)
    plt.close(fig)


def plot_overlay_histogram(
    series_list,
    labels,
    bins,
    output_dir,
    filename,
    title,
    xlabel,
    ylabel="Events",
    yscale="linear",
):
    """Plot and save overlaid histograms as both PDF and PNG."""
    pdf_dir, png_dir = _ensure_output_dirs(output_dir)

    fig, ax = plt.subplots()

    for values, label in zip(series_list, labels):
        ax.hist(values, bins=bins, histtype="step", label=label)

    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_yscale(yscale)
    ax.legend(frameon=False)
    fig.tight_layout()

    pdf_path = os.path.join(pdf_dir, f"{filename}.pdf")
    png_path = os.path.join(png_dir, f"{filename}.png")

    fig.savefig(pdf_path)
    fig.savefig(png_path, dpi=300)
    plt.close(fig)
