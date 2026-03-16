
import os
import uproot
import awkward as ak
import numpy as np
import matplotlib.pyplot as plt


def load_track_theta(
    root_file,
    tree_name="events",
    begin_branch="AllTracks.trackStates_begin",
    tanlambda_branch="_AllTracks_trackStates.tanLambda",
):
    """
    Return a 1D NumPy array of reconstructed track polar angles theta
    (in radians), using one track state per track selected by
    AllTracks.trackStates_begin.

    Track-state convention:
        tanLambda = pz / pT
        lambda = arctan(tanLambda)
        theta = pi/2 - lambda
    """
    with uproot.open(root_file) as f:
        tree = f[tree_name]

        trackstate_begin = tree[begin_branch].array(library="ak")
        tanlambda_all = tree[tanlambda_branch].array(library="ak")

        # Select one tanLambda per track using the begin index
        tanlambda_per_track = tanlambda_all[trackstate_begin]

        lam = np.arctan(tanlambda_per_track)
        theta = (np.pi / 2.0) - lam

    return ak.to_numpy(ak.flatten(theta))


def plot_track_theta(root_file, output_dir, filename):
    """
    Make and save a histogram of reconstructed track polar angle theta.
    """
    pdf_dir = os.path.join(output_dir, "pdf")
    png_dir = os.path.join(output_dir, "png")

    os.makedirs(pdf_dir, exist_ok=True)
    os.makedirs(png_dir, exist_ok=True)

    theta = load_track_theta(root_file)

    if len(theta) == 0:
        raise ValueError("No valid track-theta entries were found in the input file.")

    bins = np.linspace(0.0, np.pi, 51)

    plt.figure()
    plt.hist(theta, bins=bins)
    plt.xlabel(r"Track polar angle $\theta$ [rad]")
    plt.ylabel("Tracks")
    plt.title("Track Polar-Angle Distribution")
    plt.tight_layout()

    pdf_path = os.path.join(pdf_dir, f"{filename}.pdf")
    png_path = os.path.join(png_dir, f"{filename}.png")

    plt.savefig(pdf_path)
    plt.savefig(png_path)
    plt.close()

    print(f"Read track theta values from {root_file}")
    print(f"Number of track entries: {len(theta)}")
    print(f"Mean theta: {np.mean(theta):.3f} rad")
    print(f"Saved: {pdf_path}")
    print(f"Saved: {png_path}")
