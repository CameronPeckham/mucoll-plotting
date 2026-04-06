import os
import uproot
import awkward as ak
import numpy as np
import matplotlib.pyplot as plt


def load_mcparticle_phi(root_file):
    """
    Return a 1D NumPy array of truth-level MCParticle azimuthal angles phi
    (in radians), using final-state generator particles (generatorStatus == 1).
    """
    with uproot.open(root_file) as f:
        tree = f["events"]

        px_all = tree["MCParticles/MCParticles.momentum.x"].array(library="ak")
        py_all = tree["MCParticles/MCParticles.momentum.y"].array(library="ak")
        generator_status = tree["MCParticles/MCParticles.generatorStatus"].array(library="ak")

        # Select final-state generator particles
        mask = generator_status == 1
        px = ak.to_numpy(ak.flatten(px_all[mask]))
        py = ak.to_numpy(ak.flatten(py_all[mask]))

        phi = np.arctan2(py, px)

    return phi


def plot_mcparticle_phi(root_file, output_dir, filename):
    """
    Make and save a histogram of truth-level MCParticle azimuthal angle phi.
    """
    pdf_dir = os.path.join(output_dir, "pdf")
    png_dir = os.path.join(output_dir, "png")

    os.makedirs(pdf_dir, exist_ok=True)
    os.makedirs(png_dir, exist_ok=True)

    phi = load_mcparticle_phi(root_file)

    bins = np.linspace(-np.pi, np.pi, 51)

    fig, ax = plt.subplots()
    ax.hist(phi, bins=bins)
    ax.set_xlabel(r"Azimuthal angle $\phi$ [rad]")
    ax.set_ylabel("MCParticles")
    ax.set_title("MCParticle Azimuthal-Angle Distribution")
    fig.tight_layout()

    pdf_path = os.path.join(pdf_dir, f"{filename}.pdf")
    png_path = os.path.join(png_dir, f"{filename}.png")

    fig.savefig(pdf_path)
    fig.savefig(png_path)
    plt.close(fig)

    print(f"Read MCParticle phi values from {root_file}")
    print(f"Number of MCParticle entries: {len(phi)}")
    print(f"Saved: {pdf_path}")
    print(f"Saved: {png_path}")