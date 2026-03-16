
import os
import uproot
import awkward as ak
import numpy as np
import matplotlib.pyplot as plt


def load_track_phi(
    root_file,
    tree_name="events",
    begin_branch="AllTracks.trackStates_begin",
    phi_branch="_AllTracks_trackStates.phi",
):
    """
    Return a 1D NumPy array of reconstructed track azimuthal angles phi
    (in radians), using one track state per track selected by
    AllTracks.trackStates_begin.
    """
    with uproot.open(root_file) as f:
        tree = f[tree_name]

        trackstate_begin = tree[begin_branch].array(library="ak")
        phi_all = tree[phi_branch].array(library="ak")

        # Select one phi per track using the begin index
        phi_per_track = phi_all[trackstate_begin]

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

    if len(phi) == 0:
        raise ValueError("No valid track-phi entries were found in the input file.")

    bins = np.linspace(-np.pi, np.pi, 51)

    plt.figure()
    plt.hist(phi, bins=bins)
    plt.xlabel(r"Track azimuthal angle $\phi$ [rad]")
    plt.ylabel("Tracks")
    plt.title("Track Azimuthal-Angle Distribution")
    plt.tight_layout()

    pdf_path = os.path.join(pdf_dir, f"{filename}.pdf")
    png_path = os.path.join(png_dir, f"{filename}.png")

    plt.savefig(pdf_path)
    plt.savefig(png_path)
    plt.close()

    print(f"Read track phi values from {root_file}")
    print(f"Number of track entries: {len(phi)}")
    print(f"Mean phi: {np.mean(phi):.3f} rad")
    print(f"Saved: {pdf_path}")
    print(f"Saved: {png_path}")
