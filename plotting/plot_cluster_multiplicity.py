
import os
import uproot
import awkward as ak
import numpy as np
import matplotlib.pyplot as plt


def load_cluster_multiplicity(root_file, tree_name="events", cluster_collection="PandoraClusters"):
    """
    Return a 1D NumPy array where each entry is the number of reconstructed
    clusters in one event.
    """
    with uproot.open(root_file) as f:
        tree = f[tree_name]
        clusters = tree[cluster_collection].array(library="ak")
        counts = ak.num(clusters[f"{cluster_collection}.type"], axis=1)
    return ak.to_numpy(counts)


def plot_cluster_multiplicity(root_file, output_dir, filename):
    """
    Make and save a histogram of reconstructed cluster multiplicity.
    """
    pdf_dir = os.path.join(output_dir, "pdf")
    png_dir = os.path.join(output_dir, "png")

    os.makedirs(pdf_dir, exist_ok=True)
    os.makedirs(png_dir, exist_ok=True)

    cluster_counts = load_cluster_multiplicity(root_file)

    if len(cluster_counts) == 0:
        raise ValueError("No events were found in the input file.")

    # Integer-centered bins
    max_count = int(np.max(cluster_counts))
    bins = np.arange(-0.5, max_count + 1.5, 1)

    plt.figure()
    plt.hist(cluster_counts, bins=bins)
    plt.xlabel("Reconstructed clusters per event")
    plt.ylabel("Events")
    plt.title("Cluster Multiplicity")
    plt.tight_layout()

    pdf_path = os.path.join(pdf_dir, f"{filename}.pdf")
    png_path = os.path.join(png_dir, f"{filename}.png")

    plt.savefig(pdf_path)
    plt.savefig(png_path)
    plt.close()

    print(f"Read {len(cluster_counts)} events from {root_file}")
    print(f"Cluster counts: {cluster_counts.tolist()}")
    print(f"Mean multiplicity: {np.mean(cluster_counts):.2f}")
    print(f"Saved: {pdf_path}")
    print(f"Saved: {png_path}")
