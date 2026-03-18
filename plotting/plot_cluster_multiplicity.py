
import os
import uproot
import awkward as ak
import numpy as np
import matplotlib.pyplot as plt


def load_cluster_multiplicity(root_file):
    """
    Return a 1D NumPy array where each entry is the number of reconstructed
    clusters in one event.
    """
    with uproot.open(root_file) as f:
        clusters_type = f["events"]["PandoraClusters"]["PandoraClusters.type"].array(library="ak")
        
    return ak.to_numpy(ak.num(clusters_type))


def plot_cluster_multiplicity(root_file, output_dir, filename):
    """
    Make and save a histogram of reconstructed cluster multiplicity.
    """
    pdf_dir = os.path.join(output_dir, "pdf")
    png_dir = os.path.join(output_dir, "png")

    os.makedirs(pdf_dir, exist_ok=True)
    os.makedirs(png_dir, exist_ok=True)

    cluster_counts = load_cluster_multiplicity(root_file)

    max_count = int(np.max(cluster_counts))
    bins = np.arange(0, max_count + 2, 1)

    fig, ax = plt.subplots()
    ax.hist(cluster_counts, bins=bins)
    ax.set_xlabel("Clusters per event")
    ax.set_ylabel("Events")
    ax.set_title("Cluster Multiplicity")
    fig.tight_layout()

    pdf_path = os.path.join(pdf_dir, f"{filename}.pdf")
    png_path = os.path.join(png_dir, f"{filename}.png")

    fig.savefig(pdf_path)
    fig.savefig(png_path)
    plt.close()

    print(f"Read {len(cluster_counts)} events from {root_file}")
    print(f"Saved: {pdf_path}")
    print(f"Saved: {png_path}")
