"""Generic plotting helpers shared by many workflows.
"""

import os
import matplotlib.pyplot as plt


def plot_overlay_hist1d(values_a, values_b, bins, xlabel, ylabel, title, label_a, label_b, output_dir, filename, yscale=None, hist_kwargs=None):
    hist_kwargs = hist_kwargs or {"histtype": "step", "linewidth": 1.5}

    pdf_dir = os.path.join(output_dir, "pdf")
    png_dir = os.path.join(output_dir, "png")

    os.makedirs(pdf_dir, exist_ok=True)
    os.makedirs(png_dir, exist_ok=True)

    fig, ax = plt.subplots()
    ax.hist(values_a, bins=bins, label=label_a, **hist_kwargs)
    ax.hist(values_b, bins=bins, label=label_b, **hist_kwargs)
    if yscale is not None:
        ax.set_yscale(yscale)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.legend()
    fig.tight_layout()

    pdf_path = os.path.join(pdf_dir, f"{filename}.pdf")
    png_path = os.path.join(png_dir, f"{filename}.png")

    fig.savefig(pdf_path)
    fig.savefig(png_path)
    plt.close(fig)
    
    return pdf_path, png_path
