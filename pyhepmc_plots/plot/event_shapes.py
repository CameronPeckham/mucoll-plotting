import numpy as np
from mucoll_event_shapes import (
    compute_spherical_isotropy,
    compute_thrust_and_axis,
    compute_tensor_event_shapes,
    sphere_reference,
)
from pyhepmc_plots.common import (
    reader,
    apply_cuts,
    build_histograms,
    collect_samples,
    plot_sample_histogram_grid
)


HISTOGRAM_SPECS = {
    "one_minus_thrust": {
        "type": "event_shape",
        "field": "one_minus_thrust",
        "bins": np.linspace(0.0, 0.5, 51),
        "title": "One Minus Thrust",
        "xlabel": r"$1 - T$",
        "ylabel": "Probability density",
        "yscale": "log"
    },
    "sphericity": {
        "type": "event_shape",
        "field": "sphericity",
        "bins": np.linspace(0.0, 1.0, 51),
        "title": "Sphericity",
        "xlabel": r"$S$",
        "ylabel": "Probability density",
        "yscale": "log"
    },
    "aplanarity": {
        "type": "event_shape",
        "field": "aplanarity",
        "bins": np.linspace(0.0, 0.5, 51),
        "title": "Aplanarity",
        "xlabel": r"$A$",
        "ylabel": "Probability density",
        "yscale": "log"
    },
    "c_parameter": {
        "type": "event_shape",
        "field": "c_parameter",
        "bins": np.linspace(0.0, 1.0, 51),
        "title": "C-Parameter",
        "xlabel": r"$C$",
        "ylabel": "Probability density",
        "yscale": "log"
    },
    "d_parameter": {
        "type": "event_shape",
        "field": "d_parameter",
        "bins": np.linspace(0.0, 1.0, 51),
        "title": "D-Parameter",
        "xlabel": r"$D$",
        "ylabel": "Probability density",
        "yscale": "log"
    },
    "one_minus_isotropy": {
        "type": "event_shape",
        "field": "one_minus_isotropy",
        # I_sph above 1 gives negative values; retain the existing raw range.
        "bins": np.linspace(-0.1, 1.0, 51),
        "title": "One Minus Spherical Isotropy",
        "xlabel": r"$1 - I_{\mathrm{sph}}$",
        "ylabel": "Probability density",
        "yscale": "log"
    }
}


def collect_histograms(input_file, cuts):
    histograms = build_histograms(HISTOGRAM_SPECS)
    isotropy_reference = sphere_reference(nval=2)
    
    for particles in reader(input_file):
        selected = apply_cuts(particles, cuts)
        if selected is None:
            continue

        momenta = np.column_stack((selected["px"], selected["py"], selected["pz"]))
        thrust, _ = compute_thrust_and_axis(momenta)
        tensor_shapes = compute_tensor_event_shapes(momenta)
        if tensor_shapes is None:
            continue
        # Measure in the supplied frame, adding a massless recoil particle.
        isotropy = compute_spherical_isotropy(
            momenta, energies=selected["energy"], reference=isotropy_reference,
            recoil=True,
        )
        
        histograms["one_minus_thrust"] += np.histogram(1.0 - thrust, HISTOGRAM_SPECS["one_minus_thrust"]["bins"])[0]
        histograms["sphericity"] += np.histogram(tensor_shapes["sphericity"], HISTOGRAM_SPECS["sphericity"]["bins"])[0]
        histograms["aplanarity"] += np.histogram(tensor_shapes["aplanarity"], HISTOGRAM_SPECS["aplanarity"]["bins"])[0]
        histograms["c_parameter"] += np.histogram(tensor_shapes["c_parameter"], HISTOGRAM_SPECS["c_parameter"]["bins"])[0]
        histograms["d_parameter"] += np.histogram(tensor_shapes["d_parameter"], HISTOGRAM_SPECS["d_parameter"]["bins"])[0]
        histograms["one_minus_isotropy"] += np.histogram(1.0 - isotropy, HISTOGRAM_SPECS["one_minus_isotropy"]["bins"])[0]

    # Normalize each observable over its own valid, in-range entries.
    for name, counts in histograms.items():
        density = counts.astype(float)
        total = counts.sum()
        if total:
            density /= total * np.diff(HISTOGRAM_SPECS[name]["bins"])
        histograms[name] = density

    return histograms

def run(samples, output_dir, cuts):
    sample_histograms = collect_samples(samples, cuts, collect_histograms)

    plot_sample_histogram_grid(
        sample_histograms=sample_histograms,
        specs=HISTOGRAM_SPECS,
        names=["one_minus_thrust", "sphericity", "aplanarity", "c_parameter", "d_parameter", "one_minus_isotropy"],
        output_dir=output_dir,
        filename=f"event_shape_distributions",
        num_cols=3,
    )
