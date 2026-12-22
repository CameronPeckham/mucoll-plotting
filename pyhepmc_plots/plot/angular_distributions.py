import numpy as np
from pyhepmc_plots.common import (
    reader,
    apply_cuts,
    build_histograms,
    collect_samples,
    plot_sample_histogram_grid
)


HISTOGRAM_SPECS = {
    "phi": {
        "bins": np.linspace(-180, 180, 51),
        "title": "Azimuthal Angle",
        "xlabel": r"$\phi$ [deg]",
        "ylabel": "Particles / (event deg)"
    },
    "theta": {
            "bins": np.linspace(0, 180, 51),
            "title": "Polar Angle",
            "xlabel": r"$\theta$ [deg]",
            "ylabel": "Particles / (event deg)"
        }
}


def collect_histograms(input_file, cuts):
    histograms = build_histograms(HISTOGRAM_SPECS)
    events_processed = 0

    for particles in reader(input_file):
        events_processed += 1
        selected = apply_cuts(particles, cuts)
        if selected is None:
            continue

        has_phi = selected["pt"] > 0
        
        histograms["phi"] += np.histogram(selected["phi"][has_phi], HISTOGRAM_SPECS["phi"]["bins"])[0]
        histograms["theta"] += np.histogram(selected["theta"], HISTOGRAM_SPECS["theta"]["bins"])[0]

    # Use all processed events so event cuts retain their acceptance effect.
    for name, counts in histograms.items():
        density = counts.astype(float)
        if events_processed:
            density /= events_processed * np.diff(HISTOGRAM_SPECS[name]["bins"])
        histograms[name] = density

    return histograms

def run(samples, output_dir, cuts):
    sample_histograms = collect_samples(samples, cuts, collect_histograms)
    
    plot_sample_histogram_grid(
        sample_histograms=sample_histograms,
        specs=HISTOGRAM_SPECS,
        names=["phi", "theta"],
        output_dir=output_dir,
        filename=f"angle_distributions",
)