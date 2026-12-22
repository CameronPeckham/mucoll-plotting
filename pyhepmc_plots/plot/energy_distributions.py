import numpy as np
from pyhepmc_plots.common import (
    reader,
    apply_cuts,
    build_histograms,
    collect_samples,
    plot_sample_histogram_grid
)


HISTOGRAM_SPECS = {
    "energy": {
        "bins": np.linspace(0.0, 11000.0, 51),
        "title": "Particle Energy",
        "xlabel": r"$E_i$ [GeV]",
        "ylabel": "Particles / (event GeV)",
        "yscale": "log"
    },
    "pt": {
        "bins": np.linspace(0.0, 11000.0, 51),
        "title": "Particle Transverse Momentum",
        "xlabel": r"$p_{\mathrm{T},i}$ [GeV]",
        "ylabel": "Particles / (event GeV)",
        "yscale": "log"
    },
    "event_energy": {
        "bins": np.linspace(0.0, 11000.0, 51),
        "title": "Total Energy",
        "xlabel": r"$E_{\mathrm{tot}} = \sum_i E_i$ [GeV]",
        "ylabel": "Probability density [GeV⁻¹]",
        "yscale": "log"
    },
    "event_pt": {
        "bins": np.linspace(0.0, 11000.0, 51),
        "title": "Scalar Sum of Transverse Momenta",
        "xlabel": r"$S_{\mathrm{T}} = \sum_i p_{\mathrm{T},i}$ [GeV]",
        "ylabel": "Probability density [GeV⁻¹]",
        "yscale": "log"
    },
    "energy_log": {
        "bins": np.geomspace(1.0, 11000.0, 51),
        "title": "Particle Energy",
        "xlabel": r"$E_i$ [GeV]",
        "ylabel": "Particles / (event GeV)",
        "xscale": "log",
        "yscale": "log"
    },
    "pt_log": {
        "bins": np.geomspace(1.0, 11000.0, 51),
        "title": "Particle Transverse Momentum",
        "xlabel": r"$p_{\mathrm{T},i}$ [GeV]",
        "ylabel": "Particles / (event GeV)",
        "xscale": "log",
        "yscale": "log"            
    },
    "event_energy_log": {
        "bins": np.geomspace(1.0, 11000.0, 51),
        "title": "Total Energy",
        "xlabel": r"$E_{\mathrm{tot}} = \sum_i E_i$ [GeV]",
        "ylabel": "Probability density [GeV⁻¹]",
        "xscale": "log",
        "yscale": "log"   
    },
    "event_pt_log": {
        "bins": np.geomspace(1.0, 11000.0, 51),
        "title": "Scalar Sum of Transverse Momenta",
        "xlabel": r"$S_{\mathrm{T}} = \sum_i p_{\mathrm{T},i}$ [GeV]",
        "ylabel": "Probability density [GeV⁻¹]",
        "xscale": "log",
        "yscale": "log"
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
        
        histograms["energy"] += np.histogram(selected["energy"], HISTOGRAM_SPECS["energy"]["bins"])[0]
        histograms["pt"] += np.histogram(selected["pt"], HISTOGRAM_SPECS["pt"]["bins"])[0]
        histograms["event_energy"] += np.histogram(np.sum(selected["energy"]), HISTOGRAM_SPECS["event_energy"]["bins"])[0]
        histograms["event_pt"] += np.histogram(np.sum(selected["pt"]), HISTOGRAM_SPECS["event_pt"]["bins"])[0]
        histograms["energy_log"] += np.histogram(selected["energy"], HISTOGRAM_SPECS["energy_log"]["bins"])[0]
        histograms["pt_log"] += np.histogram(selected["pt"], HISTOGRAM_SPECS["pt_log"]["bins"])[0]
        histograms["event_energy_log"] += np.histogram(np.sum(selected["energy"]), HISTOGRAM_SPECS["event_energy_log"]["bins"])[0]
        histograms["event_pt_log"] += np.histogram(np.sum(selected["pt"]), HISTOGRAM_SPECS["event_pt_log"]["bins"])[0]

    # Event totals are unit-area densities; object spectra are yields per
    # processed event, including events rejected by the event-energy cut.
    for name, counts in histograms.items():
        density = counts.astype(float)
        denominator = counts.sum() if name.startswith("event_") else events_processed
        if denominator:
            density /= denominator * np.diff(HISTOGRAM_SPECS[name]["bins"])
        histograms[name] = density

    return histograms

def run(samples, output_dir, cuts):
    sample_histograms = collect_samples(samples, cuts, collect_histograms)
        
    plot_sample_histogram_grid(
        sample_histograms=sample_histograms,
        specs=HISTOGRAM_SPECS,
        names=["energy", "pt", "event_energy", "event_pt", "energy_log", "pt_log", "event_energy_log", "event_pt_log"],
        output_dir=output_dir,
        filename=f"energy_distributions",
    )
