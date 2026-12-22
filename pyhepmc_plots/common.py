import os
from math import ceil
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pyhepmc



def reader(file):
    """Select final-state generator-level particles and return object-level quantities."""
    with pyhepmc.open(file) as f:
        for event in f:
            particles = event.numpy.particles
            mask = particles.status == 1

            pdg = particles.pid[mask]
            energy = particles.e[mask]
            px = particles.px[mask]
            py = particles.py[mask]
            pz = particles.pz[mask]
            pt = np.sqrt(px**2 + py**2)
            phi = np.degrees(np.arctan2(py, px))
            theta = np.degrees(np.arctan2(pt, pz))

            yield {
                "pdg": pdg,
                "energy": energy,
                "px": px,
                "py": py,
                "pz": pz,
                "pt": pt,
                "phi": phi,
                "theta": theta
            }



def apply_cuts(particles, cuts):
    """Apply optional theta, energy, neutrino cuts."""
    # Object masks filter entries inside each event.
    min_theta = cuts["min_theta"]
    max_theta = cuts["max_theta"]
    min_obj_energy = cuts["min_energy"]
    remove_neutrinos = cuts["remove_neutrinos"]
    min_event_energy = cuts["min_event_energy"]
    
    theta = particles["theta"]
    obj_energy = particles["energy"]
    object_mask = np.ones(theta.shape, dtype=bool)

    if min_theta is not None:
        object_mask = object_mask & (theta >= min_theta)

    if max_theta is not None:
        object_mask = object_mask & (theta <= max_theta)

    if min_obj_energy is not None:
        object_mask = object_mask & (obj_energy >= min_obj_energy)

    if remove_neutrinos:
        abs_pdg = np.abs(particles["pdg"])
        neutrino_cut = (abs_pdg != 12) & (abs_pdg != 14) & (abs_pdg != 16)
        object_mask = object_mask & neutrino_cut

    filtered_particles = {key: value[object_mask] for key, value in particles.items()}
    
    # Event energy is evaluated only from objects that survived the cuts above.
    if min_event_energy is not None:
        if np.sum(filtered_particles["energy"]) < min_event_energy:
            return None

    return filtered_particles



def build_histograms(specs):
    """Create an empty array for every histogram spec."""
    histograms = {}
    for name, spec in specs.items():
        histograms[name] = np.zeros(len(spec["bins"]) - 1, dtype=np.int64)
    return histograms



def collect_samples(samples, cuts, collect_histograms):
    """Build a separate histogram collection for each labeled sample."""
    results = []

    for sample in samples:
        histograms = collect_histograms(sample["input_file"], cuts)
        results.append((sample["label"], histograms))

    return results



def plot_histogram_grid(
    histograms,
    label,
    specs,
    names,
    output_dir,
    filename,
    num_cols=4
):
    """Render one collection's histograms in a shared grid."""
    n_plots = len(names)
    n_cols = min(num_cols, n_plots)
    n_rows = ceil(n_plots / n_cols)

    fig, axes = plt.subplots(
        n_rows,
        n_cols,
        figsize=(5 * n_cols, 3.8 * n_rows),
        layout="constrained",
        squeeze=False,
    )
    axes = axes.ravel()

    for ax, name in zip(axes, names):
        spec = specs[name]

        counts = histograms[name]
        ax.stairs(counts, spec["bins"], label=label)
        ax.set_title(spec["title"])
        ax.set_xlabel(spec["xlabel"])
        ax.set_ylabel(spec["ylabel"])
        ax.set_xscale(spec.get("xscale", "linear"))
        ax.set_yscale(spec.get("yscale", "linear"))
        ax.legend(frameon=False)

    for ax in axes[n_plots:]:
        ax.set_visible(False)

    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, f"{filename}.png")
    fig.savefig(output_path, dpi=300)
    plt.close(fig)
    print(f"Wrote {output_path}", flush=True)



def plot_sample_histogram_grid(
    sample_histograms,
    specs,
    names,
    output_dir,
    filename,
    num_cols=4,
):
    """Overlay sample histograms already normalized by their plot modules."""
    n_plots = len(names)
    n_cols = min(num_cols, n_plots)
    n_rows = ceil(n_plots / n_cols)

    fig, axes = plt.subplots(
        n_rows,
        n_cols,
        figsize=(5 * n_cols, 3.8 * n_rows),
        layout="constrained",
        squeeze=False,
    )
    axes = axes.ravel()

    for ax, name in zip(axes, names):
        spec = specs[name]
        bins = spec["bins"]

        for label, histograms in sample_histograms:
            counts = histograms[name]
            ax.stairs(counts, bins, label=label)

        ax.set_title(spec["title"])
        ax.set_xlabel(spec["xlabel"])
        ax.set_ylabel(spec["ylabel"])
        ax.set_xscale(spec.get("xscale", "linear"))
        ax.set_yscale(spec.get("yscale", "linear"))
        ax.legend(frameon=False)

    for ax in axes[n_plots:]:
        ax.set_visible(False)

    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, f"{filename}.png")
    fig.savefig(output_path, dpi=300)
    plt.close(fig)
    print(f"Wrote {output_path}", flush=True)
