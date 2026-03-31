import os
import uproot
import awkward as ak
import numpy as np
import matplotlib.pyplot as plt


def load_cluster_phi(root_file):
    """
    Return a 1D NumPy array of reconstructed cluster azimuthal angles phi
    (in radians), using the PandoraClusters.phi branch.
    """
    with uproot.open(root_file) as f:
        phi = f["events"]["PandoraClusters"]["PandoraClusters.phi"].array(library="ak")

    return ak.to_numpy(ak.flatten(phi))


def plot_cluster_phi(root_file, output_dir, filename):
    """
    Make and save a histogram of reconstructed cluster azimuthal angle phi.
    """
    pdf_dir = os.path.join(output_dir, "pdf")
    png_dir = os.path.join(output_dir, "png")

    os.makedirs(pdf_dir, exist_ok=True)
    os.makedirs(png_dir, exist_ok=True)

    phi = load_cluster_phi(root_file)

    bins = np.linspace(-np.pi, np.pi, 51)

    fig, ax = plt.subplots()
    ax.hist(phi, bins=bins)
    ax.set_xlabel(r"Azimuthal-Angle $\phi$ [rad]")
    ax.set_ylabel("Clusters")
    ax.set_title("Cluster Azimuthal-Angle Distribution")
    fig.tight_layout()

    pdf_path = os.path.join(pdf_dir, f"{filename}.pdf")
    png_path = os.path.join(png_dir, f"{filename}.png")

    fig.savefig(pdf_path)
    fig.savefig(png_path)
    plt.close()

    print(f"Read cluster phi values from {root_file}")
    print(f"Number of cluster entries: {len(phi)}")
    print(f"Saved: {pdf_path}")
    print(f"Saved: {png_path}")
