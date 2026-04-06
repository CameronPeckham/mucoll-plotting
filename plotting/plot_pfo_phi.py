import os
import uproot
import awkward as ak
import numpy as np
import matplotlib.pyplot as plt


def load_pfo_phi(root_file):
    """
    Return a 1D NumPy array of reconstructed PFO azimuthal angles phi
    (in radians), computed from the PFO momentum components.
    """
    with uproot.open(root_file) as f:
        tree = f["events"]

        px = tree["PandoraPFOs/PandoraPFOs.momentum.x"].array(library="ak")
        py = tree["PandoraPFOs/PandoraPFOs.momentum.y"].array(library="ak")

        px = ak.to_numpy(ak.flatten(px))
        py = ak.to_numpy(ak.flatten(py))

        phi = np.arctan2(py, px)

    return phi


def plot_pfo_phi(root_file, output_dir, filename):
    """
    Make and save a histogram of reconstructed PFO azimuthal angle phi.
    """
    pdf_dir = os.path.join(output_dir, "pdf")
    png_dir = os.path.join(output_dir, "png")

    os.makedirs(pdf_dir, exist_ok=True)
    os.makedirs(png_dir, exist_ok=True)

    phi = load_pfo_phi(root_file)

    bins = np.linspace(-np.pi, np.pi, 51)

    fig, ax = plt.subplots()
    ax.hist(phi, bins=bins)
    ax.set_xlabel(r"Azimuthal angle $\phi$ [rad]")
    ax.set_ylabel("PFOs")
    ax.set_title("PFO Azimuthal-Angle Distribution")
    fig.tight_layout()

    pdf_path = os.path.join(pdf_dir, f"{filename}.pdf")
    png_path = os.path.join(png_dir, f"{filename}.png")

    fig.savefig(pdf_path)
    fig.savefig(png_path)
    plt.close()

    print(f"Read PFO phi values from {root_file}")
    print(f"Number of PFO entries: {len(phi)}")
    print(f"Saved: {pdf_path}")
    print(f"Saved: {png_path}")
