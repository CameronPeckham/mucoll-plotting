import os
import uproot
import awkward as ak
import numpy as np
import matplotlib.pyplot as plt


def load_pfo_theta(root_file):
    """
    Return a 1D NumPy array of reconstructed PFO polar angles theta
    (in radians), computed from the PFO momentum components.
    """
    with uproot.open(root_file) as f:
        tree = f["events"]

        px = tree["PandoraPFOs/PandoraPFOs.momentum.x"].array(library="ak")
        py = tree["PandoraPFOs/PandoraPFOs.momentum.y"].array(library="ak")
        pz = tree["PandoraPFOs/PandoraPFOs.momentum.z"].array(library="ak")

        px = ak.to_numpy(ak.flatten(px))
        py = ak.to_numpy(ak.flatten(py))
        pz = ak.to_numpy(ak.flatten(pz))

        pT = np.sqrt(px**2 + py**2)
        theta = np.arctan2(pT, pz)

    return theta


def plot_pfo_theta(root_file, output_dir, filename):
    """
    Make and save a histogram of reconstructed PFO polar angle theta.
    """
    pdf_dir = os.path.join(output_dir, "pdf")
    png_dir = os.path.join(output_dir, "png")

    os.makedirs(pdf_dir, exist_ok=True)
    os.makedirs(png_dir, exist_ok=True)

    theta = load_pfo_theta(root_file)

    bins = np.linspace(0.0, np.pi, 51)

    fig, ax = plt.subplots()
    ax.hist(theta, bins=bins)
    ax.set_xlabel(r"Polar angle $\theta$ [rad]")
    ax.set_ylabel("PFOs")
    ax.set_title("PFO Polar-Angle Distribution")
    fig.tight_layout()

    pdf_path = os.path.join(pdf_dir, f"{filename}.pdf")
    png_path = os.path.join(png_dir, f"{filename}.png")

    plt.savefig(pdf_path)
    plt.savefig(png_path)
    plt.close()

    print(f"Read PFO theta values from {root_file}")
    print(f"Number of PFO entries: {len(theta)}")
    print(f"Saved: {pdf_path}")
    print(f"Saved: {png_path}")
