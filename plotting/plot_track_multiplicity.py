
import os
import uproot
import awkward as ak
import numpy as np
import matplotlib.pyplot as plt


def load_track_multiplicity(root_file, tree_name="events", track_collection="AllTracks"):
    """
    Return a 1D NumPy array where each entry is the number of reconstructed
    tracks in one event.
    """
    with uproot.open(root_file) as f:
        tree = f[tree_name]
        tracks = tree[track_collection].array(library="ak")
        counts = ak.num(tracks[f"{track_collection}.type"], axis=1)
    return ak.to_numpy(counts)


def plot_track_multiplicity(root_file, output_dir, filename):
    """
    Make and save a histogram of reconstructed track multiplicity.
    """
    pdf_dir = os.path.join(output_dir, "pdf")
    png_dir = os.path.join(output_dir, "png")

    os.makedirs(pdf_dir, exist_ok=True)
    os.makedirs(png_dir, exist_ok=True)

    track_counts = load_track_multiplicity(root_file)

    if len(track_counts) == 0:
        raise ValueError("No events were found in the input file.")

    # Integer-centered bins
    max_count = int(np.max(track_counts))
    bins = np.arange(-0.5, max_count + 1.5, 1)

    plt.figure()
    plt.hist(track_counts, bins=bins)
    plt.xlabel("Reconstructed tracks per event")
    plt.ylabel("Events")
    plt.title("Track Multiplicity")
    plt.tight_layout()

    pdf_path = os.path.join(pdf_dir, f"{filename}.pdf")
    png_path = os.path.join(png_dir, f"{filename}.png")

    plt.savefig(pdf_path)
    plt.savefig(png_path)
    plt.close()

    print(f"Read {len(track_counts)} events from {root_file}")
    print(f"Track counts: {track_counts.tolist()}")
    print(f"Mean multiplicity: {np.mean(track_counts):.2f}")
    print(f"Saved: {pdf_path}")
    print(f"Saved: {png_path}")
