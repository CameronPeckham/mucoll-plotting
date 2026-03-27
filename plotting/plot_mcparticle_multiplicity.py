
import os
import uproot
import awkward as ak
import numpy as np
import matplotlib.pyplot as plt


def load_mcparticle_multiplicity(root_file):
    """
    Return a 1D NumPy array where each entry is the number of MCParticles
    (truth particles) in one event.
    """
    with uproot.open(root_file) as f:
        mcparticles_pdg = f["events"]["MCParticles"]["MCParticles.PDG"].array(library="ak")
        
    return ak.to_numpy(ak.num(mcparticles_pdg))


def plot_mcparticle_multiplicity(root_file, output_dir, filename):
    """
    Make and save a histogram of MCParticle multiplicity.
    """
    pdf_dir = os.path.join(output_dir, "pdf")
    png_dir = os.path.join(output_dir, "png")

    os.makedirs(pdf_dir, exist_ok=True)
    os.makedirs(png_dir, exist_ok=True)

    mcparticle_counts = load_mcparticle_multiplicity(root_file)

    max_count = int(np.max(mcparticle_counts))
    bins = np.arange(0, max_count + 2, 1)

    fig, ax = plt.subplots()
    ax.hist(mcparticle_counts, bins=bins)
    ax.set_xlabel("MCParticles per event")
    ax.set_ylabel("Events")
    ax.set_title("MCParticle Multiplicity")
    plt.tight_layout()

    pdf_path = os.path.join(pdf_dir, f"{filename}.pdf")
    png_path = os.path.join(png_dir, f"{filename}.png")

    fig.savefig(pdf_path)
    fig.savefig(png_path)
    plt.close()

    print(f"Read {len(mcparticle_counts)} events from {root_file}")
    print(f"Saved: {pdf_path}")
    print(f"Saved: {png_path}")