
import os
import uproot
import awkward as ak
import numpy as np
import matplotlib.pyplot as plt


def load_track_theta(root_file):
    """
    Return a 1D NumPy array of reconstructed track polar angles theta
    (in radians), using the interaction point track state for each track 
    selected by AllTracks.trackStates_begin + 1.
    """
    with uproot.open(root_file) as f:
        tree = f["events"]

        trackstate_begin = tree["AllTracks.trackStates_begin"].array(library="ak")
        tanlambda_all = tree["_AllTracks_trackStates.tanLambda"].array(library="ak")

        # Select interaction point (index 1) for each track (awkward arrays allow for layered masking)
        tanlambda = tanlambda_all[trackstate_begin + 1]
        tanlambda = ak.to_numpy(ak.flatten(tanlambda))

        # tan(lambda) = pz / pT = cot(theta), so theta = arctan2(1, tanlambda)
        theta = np.arctan2(1.0, tanlambda)

    return theta
        

def plot_track_theta(root_file, output_dir, filename):
    """
    Make and save a histogram of reconstructed track polar angle theta.
    """
    pdf_dir = os.path.join(output_dir, "pdf")
    png_dir = os.path.join(output_dir, "png")

    os.makedirs(pdf_dir, exist_ok=True)
    os.makedirs(png_dir, exist_ok=True)

    theta = load_track_theta(root_file)

    bins = np.linspace(0.0, np.pi, 51)

    fig, ax = plt.subplots()
    ax.hist(theta, bins=bins)
    ax.set_xlabel(r"Polar angle $\theta$ [rad]")
    ax.set_ylabel("Tracks")
    ax.set_title("Track Polar-Angle Distribution")
    fig.tight_layout()

    pdf_path = os.path.join(pdf_dir, f"{filename}.pdf")
    png_path = os.path.join(png_dir, f"{filename}.png")

    plt.savefig(pdf_path)
    plt.savefig(png_path)
    plt.close()

    print(f"Read track theta values from {root_file}")
    print(f"Number of track entries: {len(theta)}")
    print(f"Saved: {pdf_path}")
    print(f"Saved: {png_path}")