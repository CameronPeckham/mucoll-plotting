
import os
import uproot
import awkward as ak
import numpy as np
import matplotlib.pyplot as plt


def load_pfo_multiplicity(root_file, tree_name="events", pfo_collection="PandoraPFOs"):
    """
    Return a 1D NumPy array where each entry is the number of reconstructed
    particle-flow objects in one event.
    """
    with uproot.open(root_file) as f:
        tree = f[tree_name]
        pfos = tree[pfo_collection].array(library="ak")
        counts = ak.num(pfos[f"{pfo_collection}.PDG"], axis=1)
    return ak.to_numpy(counts)


def plot_pfo_multiplicity(root_file, output_dir, filename):
    """
    Make and save a histogram of reconstructed particle-flow-object multiplicity.
    """
    pdf_dir = os.path.join(output_dir, "pdf")
    png_dir = os.path.join(output_dir, "png")

    os.makedirs(pdf_dir, exist_ok=True)
    os.makedirs(png_dir, exist_ok=True)

    pfo_counts = load_pfo_multiplicity(root_file)

    if len(pfo_counts) == 0:
        raise ValueError("No events were found in the input file.")

    max_count = int(np.max(pfo_counts))
    bins = np.arange(-0.5, max_count + 1.5, 1)

    plt.figure()
    plt.hist(pfo_counts, bins=bins)
    plt.xlabel("Reconstructed PFOs per event")
    plt.ylabel("Events")
    plt.title("PFO Multiplicity")
    plt.tight_layout()

    pdf_path = os.path.join(pdf_dir, f"{filename}.pdf")
    png_path = os.path.join(png_dir, f"{filename}.png")

    plt.savefig(pdf_path)
    plt.savefig(png_path)
    plt.close()

    print(f"Read {len(pfo_counts)} events from {root_file}")
    print(f"PFO counts: {pfo_counts.tolist()}")
    print(f"Mean multiplicity: {np.mean(pfo_counts):.2f}")
    print(f"Saved: {pdf_path}")
    print(f"Saved: {png_path}")
