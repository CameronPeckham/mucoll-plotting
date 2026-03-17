
import os
import uproot
import awkward as ak
import numpy as np
import matplotlib.pyplot as plt
import fastjet as fj


def load_track_theta_fastjet(
    root_file,
    tree_name="events",
    begin_branch="AllTracks.trackStates_begin",
    phi_branch="_AllTracks_trackStates.phi",
    tanlambda_branch="_AllTracks_trackStates.tanLambda",
):
    """
    Return a 1D NumPy array of reconstructed track polar angles theta
    (in radians), using the first track state for each track selected by
    AllTracks.trackStates_begin.

    Method:
        1. Select one track state per track using trackStates_begin.
        2. Reconstruct a momentum direction from (phi, tanLambda):
               px = cos(phi)
               py = sin(phi)
               pz = tanLambda
           This corresponds to choosing pT = 1, which is sufficient because
           theta depends only on direction, not overall momentum scale.
        3. Build a massless FastJet PseudoJet and extract theta directly.
    """
    with uproot.open(root_file) as f:
        tree = f[tree_name]

        trackstate_begin = tree[begin_branch].array(library="ak")
        phi_all = tree[phi_branch].array(library="ak")
        tanlambda_all = tree[tanlambda_branch].array(library="ak")

        # Select first track state for each track
        phi = phi_all[trackstate_begin]
        tanlambda = tanlambda_all[trackstate_begin]

        # Build momentum components with arbitrary pT = 1
        px = np.cos(phi)
        py = np.sin(phi)
        pz = tanlambda
        E = np.sqrt(px**2 + py**2 + pz**2)

        # Flatten event structure
        px_flat = ak.to_numpy(ak.flatten(px))
        py_flat = ak.to_numpy(ak.flatten(py))
        pz_flat = ak.to_numpy(ak.flatten(pz))
        E_flat = ak.to_numpy(ak.flatten(E))

        theta = np.array(
            [fj.PseudoJet(px_i, py_i, pz_i, E_i).theta()
             for px_i, py_i, pz_i, E_i in zip(px_flat, py_flat, pz_flat, E_flat)]
        )

    return theta


def plot_track_theta_fastjet(root_file, output_dir, filename):
    """
    Make and save a histogram of reconstructed track polar angle theta.
    """
    pdf_dir = os.path.join(output_dir, "pdf")
    png_dir = os.path.join(output_dir, "png")

    os.makedirs(pdf_dir, exist_ok=True)
    os.makedirs(png_dir, exist_ok=True)

    theta = load_track_theta_fastjet(root_file)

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