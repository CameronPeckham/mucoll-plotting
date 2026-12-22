import numpy as np
from pyhepmc_plots.common import (
    reader,
    apply_cuts,
    build_histograms,
    collect_samples,
    plot_sample_histogram_grid
)


HISTOGRAM_SPECS = {
    "multiplicity": {
        "bins": np.linspace(0, 800, 51),
        "title": "Object Multiplicity",
        "xlabel": "Objects per Event",
        "ylabel": "Probability density",
    },
    "multiplicity_log": {
        "bins": np.linspace(0, 800, 51),
        "title": "Object Multiplicity",
        "xlabel": "Objects per Event",
        "ylabel": "Probability density",
        "yscale": "log"
    }
}


def collect_histograms(input_file, cuts):
    histograms = build_histograms(HISTOGRAM_SPECS)

    for particles in reader(input_file):
        selected = apply_cuts(particles, cuts)
        if selected is None:
            continue
        
        histograms["multiplicity"] += np.histogram(len(selected["pdg"]), HISTOGRAM_SPECS["multiplicity"]["bins"])[0]
        histograms["multiplicity_log"] += np.histogram(len(selected["pdg"]), HISTOGRAM_SPECS["multiplicity_log"]["bins"])[0]
    
    # Unit area over the entries inside the plotted range.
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
        names=["multiplicity", "multiplicity_log"],
        output_dir=output_dir,
        filename=f"multiplicity",
)