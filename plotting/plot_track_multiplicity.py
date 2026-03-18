
import os
import uproot
import awkward as ak
import numpy as np
import matplotlib.pyplot as plt

root_file = "/users/ccpeckha/data/mucoll/ccpeckha/jobs/job_0_WW/reco_output_0.edm4hep.root"

def load_track_multiplicity(root_file):
    """
    Return a 1D NumPy array where each entry is the number of reconstructed
    tracks per one event.

    Notes:
    - The object returned by uproot.open is a nested python mapping (same
      structure as a python dictionary).
    - Each entry of the awkward array tracks_type is a jagged array of ints
      (length number of tracks) that corresponds to an event.
    """
    with uproot.open(root_file) as f:
        tracks_type = f["events"]["AllTracks"]["AllTracks.type"].array(library="ak")
        print(f["event"].num_entries)
    
    return ak.to_numpy(ak.num(tracks_type))

load_track_multiplicity(root_file)

def plot_track_multiplicity(root_file, output_dir, filename):
    """
    Make and save a histogram of reconstructed track multiplicity.
    """
    pdf_dir = os.path.join(output_dir, "pdf")
    png_dir = os.path.join(output_dir, "png")

    os.makedirs(pdf_dir, exist_ok=True)
    os.makedirs(png_dir, exist_ok=True)

    track_counts = load_track_multiplicity(root_file)

    max_count = int(np.max(track_counts))
    bins = np.arange(0, max_count + 2, 1)

    fig, ax = plt.subplots()
    ax.hist(track_counts, bins=bins)
    ax.set_xlabel("Tracks per event")
    ax.set_ylabel("Events")
    ax.set_title("Track Multiplicity")
    fig.tight_layout()

    pdf_path = os.path.join(pdf_dir, f"{filename}.pdf")
    png_path = os.path.join(png_dir, f"{filename}.png")

    fig.savefig(pdf_path)
    fig.savefig(png_path)
    plt.close(fig)

    print(f"Read {len(track_counts)} events from {root_file}")
    print(f"Saved: {pdf_path}")
    print(f"Saved: {png_path}")
