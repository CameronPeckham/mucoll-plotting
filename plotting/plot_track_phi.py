
import os
import uproot
import awkward as ak
import numpy as np
import matplotlib.pyplot as plt


def load_track_phi(root_file):
    """
    Return a 1D NumPy array of reconstructed track azimuthal angles phi
    (in radians), using one track state per track selected by
    AllTracks.trackStates_begin.
    """
    with uproot.open(root_file) as f:
        tree = f["events"]

        trackstate_begin = tree["AllTracks.trackStates_begin"].array(library="ak")
        phi_all = tree["_AllTracks_trackStates.phi"].array(library="ak")

        # Select first track state for each track (awkward arrays allow for layered masking).
        # AllTracks.trackStates_begin gives indices for separator zeros between each track,
        # so add 1 for the first track state.
        phi_per_track = phi_all[trackstate_begin + 1]

    return ak.to_numpy(ak.flatten(phi_per_track))


def plot_track_phi(root_file, output_dir, filename):
    """
    Make and save a histogram of reconstructed track azimuthal angle phi.
    """
    pdf_dir = os.path.join(output_dir, "pdf")
    png_dir = os.path.join(output_dir, "png")

    os.makedirs(pdf_dir, exist_ok=True)
    os.makedirs(png_dir, exist_ok=True)

    phi = load_track_phi(root_file)

    bins = np.linspace(-np.pi, np.pi, 51)

    fig, ax = plt.subplots()
    ax.hist(phi, bins=bins)
    ax.set_xlabel(r"$\phi$ [rad]")
    ax.set_ylabel("Tracks")
    ax.set_title("Track Azimuthal-Angle Distribution")
    fig.tight_layout()

    pdf_path = os.path.join(pdf_dir, f"{filename}.pdf")
    png_path = os.path.join(png_dir, f"{filename}.png")

    fig.savefig(pdf_path)
    fig.savefig(png_path)
    plt.close()

    print(f"Read track phi values from {root_file}")
    print(f"Number of track entries: {len(phi)}")
    print(f"Saved: {pdf_path}")
    print(f"Saved: {png_path}")
