import os
import uproot
import awkward as ak
import numpy as np
import matplotlib.pyplot as plt


def load_cluster_theta(root_file):
    """
    Return a 1D NumPy array of reconstructed cluster polar angles theta
    (in radians), using the PandoraClusters.iTheta branch.
    """
    with uproot.open(root_file) as f:
        theta = f["events"]["PandoraClusters"]["PandoraClusters.iTheta"].array(library="ak")

    return ak.to_numpy(ak.flatten(theta))


def plot_cluster_theta(root_file, output_dir, filename):
    """
    Make and save a histogram of reconstructed cluster polar angle theta.
    """
    pdf_dir = os.path.join(output_dir, "pdf")
    png_dir = os.path.join(output_dir, "png")

    os.makedirs(pdf_dir, exist_ok=True)
    os.makedirs(png_dir, exist_ok=True)

    theta = load_cluster_theta(root_file)

    bins = np.linspace(0.0, np.pi, 51)

    fig, ax = plt.subplots()
    ax.hist(theta, bins=bins)
    ax.set_xlabel(r"Polar angle $\theta$ [rad]")
    ax.set_ylabel("Clusters")
    ax.set_title("Cluster Polar-Angle Distribution")
    fig.tight_layout()

    pdf_path = os.path.join(pdf_dir, f"{filename}.pdf")
    png_path = os.path.join(png_dir, f"{filename}.png")

    plt.savefig(pdf_path)
    plt.savefig(png_path)
    plt.close()

    print(f"Read cluster theta values from {root_file}")
    print(f"Number of cluster entries: {len(theta)}")
    print(f"Saved: {pdf_path}")
    print(f"Saved: {png_path}")
