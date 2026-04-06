"""Generic plotting helpers shared by many workflows.
"""

import os
import matplotlib.pyplot as plt

def plot_histd(values, bins, xlabel, ylabel, title, output_dir, filename, yscale=None, hist_kwargs=None):
    pdf_dir = os.path.join(output_dir, "pdf")
    png_dir = os.path.join(output_dir, "png")

    os.makedirs(pdf_dir, exist_ok=True)
    os.makedirs(png_dir, exist_ok=True)

    fig, ax = plt.subplots()
    ax.hist(values, bins=bins, **hist_kwargs)
    if yscale is not None:
        ax.set_yscale(yscale)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    fig.tight_layout()

    pdf_path = os.path.join(pdf_dir, f"{filename}.pdf")
    png_path = os.path.join(png_dir, f"{filename}.png")

    fig.savefig(pdf_path)
    fig.savefig(png_path)
    plt.close(fig)

    return pdf_path, png_path