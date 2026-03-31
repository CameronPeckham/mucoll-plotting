import os
import uproot
import awkward as ak
import numpy as np
import matplotlib.pyplot as plt



def _unit_vector(vec):
    """Return vec / |vec| for a nonzero 3-vector."""
    norm = np.linalg.norm(vec)
    if norm == 0.0:
        raise ValueError("cannot normalize a zero vector")
    return vec / norm



def _iterative_thrust_fallback(momenta, max_iterations=100, tolerance=1e-12):
    """
    Fallback maximizer for degenerate configurations.

    This is only used when the deterministic Rivet-like search becomes
    ill-defined, for example for exactly coplanar or collinear inputs.
    """
    p = np.asarray(momenta, dtype=float)
    denominator = np.sum(np.linalg.norm(p, axis=1))
    if denominator == 0.0:
        return np.nan

    magnitudes = np.linalg.norm(p, axis=1)
    order = np.argsort(magnitudes)[::-1]
    seeds = [_unit_vector(p[i]) for i in order[: min(len(p), 25)] if magnitudes[i] > 0.0]

    total_p = np.sum(p, axis=0)
    if np.linalg.norm(total_p) > 0.0:
        seeds.append(_unit_vector(total_p))

    best_thrust = 0.0
    for axis in seeds:
        for _ in range(max_iterations):
            signs = np.sign(p @ axis)
            signs[signs == 0.0] = 1.0
            updated_axis = np.sum(signs[:, None] * p, axis=0)
            updated_norm = np.linalg.norm(updated_axis)
            if updated_norm == 0.0:
                break
            updated_axis /= updated_norm
            if np.dot(updated_axis, axis) < 0.0:
                updated_axis *= -1.0
            if np.linalg.norm(updated_axis - axis) < tolerance:
                axis = updated_axis
                break
            axis = updated_axis

        thrust = np.sum(np.abs(p @ axis)) / denominator
        best_thrust = max(best_thrust, thrust)

    return best_thrust



def compute_thrust(momenta):
    """
    Compute event thrust with a deterministic routine modeled on Rivet's
    Thrust.cc implementation.

    Parameters
    ----------
    momenta : ndarray of shape (N, 3)
        Three-momenta of the input objects in one event.

    Notes
    -----
    This follows the same overall structure as Rivet:
    - special cases for 2 and 3 particles,
    - otherwise a pairwise candidate-axis search based on sign-assigned sums.

    A small fallback iterative solver is kept only for degenerate cases where
    all candidate cross products vanish numerically.
    """
    p = np.asarray(momenta, dtype=float)
    if p.ndim != 2 or p.shape[1] != 3:
        raise ValueError("momenta must have shape (N, 3)")

    magnitudes = np.linalg.norm(p, axis=1)
    mask = magnitudes > 0.0
    p = p[mask]
    magnitudes = magnitudes[mask]

    n_particles = len(p)
    if n_particles < 2:
        return np.nan

    momentum_sum = np.sum(magnitudes)
    if momentum_sum == 0.0:
        return np.nan

    if n_particles == 2:
        return 1.0

    if n_particles == 3:
        order = np.argsort(np.sum(p * p, axis=1))[::-1]
        p_sorted = p[order]
        return 2.0 * np.linalg.norm(p_sorted[0]) / momentum_sum

    best_val = 0.0
    best_axis = None

    for k in range(1, n_particles):
        for j in range(k):
            tv = np.cross(p[j], p[k])
            if np.linalg.norm(tv) == 0.0:
                continue

            ptot = np.zeros(3, dtype=float)
            for l in range(n_particles):
                if l == j or l == k:
                    continue
                if np.dot(p[l], tv) > 0.0:
                    ptot += p[l]
                else:
                    ptot -= p[l]

            candidates = [
                ptot - p[j] - p[k],
                ptot - p[j] + p[k],
                ptot + p[j] - p[k],
                ptot + p[j] + p[k],
            ]

            for candidate in candidates:
                tval = np.dot(candidate, candidate)
                if tval > best_val:
                    best_val = tval
                    best_axis = candidate

    if best_axis is None or best_val == 0.0:
        return _iterative_thrust_fallback(p)

    axis = _unit_vector(best_axis)
    return np.sum(np.abs(p @ axis)) / momentum_sum



def load_pfo_one_minus_thrust(root_file):
    """
    Return a 1D NumPy array whose entries are (1 - T) for each event,
    using reconstructed PandoraPFOs as the input objects.
    """
    with uproot.open(root_file) as f:
        tree = f["events"]

        px_all = tree["PandoraPFOs"]["PandoraPFOs.momentum.x"].array(library="ak")
        py_all = tree["PandoraPFOs"]["PandoraPFOs.momentum.y"].array(library="ak")
        pz_all = tree["PandoraPFOs"]["PandoraPFOs.momentum.z"].array(library="ak")

    values = []

    for px_evt, py_evt, pz_evt in zip(px_all, py_all, pz_all):
        px = ak.to_numpy(px_evt)
        py = ak.to_numpy(py_evt)
        pz = ak.to_numpy(pz_evt)

        momenta = np.column_stack((px, py, pz))
        thrust = compute_thrust(momenta)

        if np.isfinite(thrust):
            values.append(1.0 - thrust)

    return np.asarray(values)



def load_mcparticle_one_minus_thrust(root_file):
    """
    Return a 1D NumPy array whose entries are (1 - T) for each event,
    using stable MCParticles as the input objects.

    Notes
    -----
    - We select generator-level final-state particles with generatorStatus == 1.
    """
    with uproot.open(root_file) as f:
        tree = f["events"]

        px_all = tree["MCParticles"]["MCParticles.momentum.x"].array(library="ak")
        py_all = tree["MCParticles"]["MCParticles.momentum.y"].array(library="ak")
        pz_all = tree["MCParticles"]["MCParticles.momentum.z"].array(library="ak")
        status_all = tree["MCParticles"]["MCParticles.generatorStatus"].array(library="ak")

    values = []

    for px_evt, py_evt, pz_evt, status_evt in zip(px_all, py_all, pz_all, status_all):
        stable_mask = status_evt == 1

        px = ak.to_numpy(px_evt[stable_mask])
        py = ak.to_numpy(py_evt[stable_mask])
        pz = ak.to_numpy(pz_evt[stable_mask])

        momenta = np.column_stack((px, py, pz))
        thrust = compute_thrust(momenta)

        if np.isfinite(thrust):
            values.append(1.0 - thrust)

    return np.asarray(values)



def plot_pfo_vs_mcparticle_thrust(root_file, output_dir, filename):
    """
    Make and save an overlaid histogram of PFO and MCParticle
    values of the event-shape variable (1 - T).
    """
    pdf_dir = os.path.join(output_dir, "pdf")
    png_dir = os.path.join(output_dir, "png")

    os.makedirs(pdf_dir, exist_ok=True)
    os.makedirs(png_dir, exist_ok=True)

    pfo_one_minus_thrust = load_pfo_one_minus_thrust(root_file)
    mcparticle_one_minus_thrust = load_mcparticle_one_minus_thrust(root_file)

    bins = np.linspace(0.0, 0.5, 51)

    fig, ax = plt.subplots()
    ax.hist(pfo_one_minus_thrust, bins=bins, histtype="step", linewidth=1.5, label="Reco PFO")
    ax.hist(mcparticle_one_minus_thrust, bins=bins, histtype="step", linewidth=1.5, label="Truth MCParticle")
    ax.set_xlabel(r"$1 - T$")
    ax.set_ylabel("Events")
    ax.set_title("PFO vs MCParticle Thrust")
    ax.legend()
    fig.tight_layout()

    pdf_path = os.path.join(pdf_dir, f"{filename}.pdf")
    png_path = os.path.join(png_dir, f"{filename}.png")

    fig.savefig(pdf_path)
    fig.savefig(png_path)
    plt.close(fig)

    print(f"Read {len(pfo_one_minus_thrust)} PFO events from {root_file}")
    print(f"Read {len(mcparticle_one_minus_thrust)} MCParticle events from {root_file}")
    print(f"Saved: {pdf_path}")
    print(f"Saved: {png_path}")
