import numpy as np

from plotting.builders.cluster import ClusterBuilder
from plotting.builders.mcparticle import MCParticleBuilder
from plotting.builders.pfo import PFOBuilder
from plotting.builders.track import TrackBuilder

from plotting.observables.energy import (
    compute_object_energy,
    compute_object_pt,
    compute_visible_energy,
    compute_ht,
)
from plotting.plotters.histograms import plot_overlay_histogram_counts_grid


def run(root_file, output_dir, job_id, theta_cut, energy_cut, max_track_pt=None, config=None):
    builders = {
        "MC particle": MCParticleBuilder(theta_cut=theta_cut, energy_cut=energy_cut),
        "Track": TrackBuilder(theta_cut=theta_cut, energy_cut=energy_cut, max_pt=max_track_pt),
        "Cluster": ClusterBuilder(theta_cut=theta_cut, energy_cut=energy_cut),
        "PFO": PFOBuilder(theta_cut=theta_cut, energy_cut=energy_cut),
    }

    plots = [
        {
            "compute": compute_object_energy,
            "bins": np.linspace(0.0, 11000.0, 51),
            "file_name": "object_energy",
            "title": "Object Energy",
            "xlabel": r"$E$ [GeV]",
            "ylabel": "Objects"
        },
        {
            "compute": compute_object_pt,
            "bins": np.linspace(0.0, 11000.0, 51),
            "file_name": "object_pt",
            "title": "Object Transverse Momentum",
            "xlabel": r"$p_T$ [GeV]",
            "ylabel": "Objects"
        },
        {
            "compute": compute_visible_energy,
            "bins": np.linspace(0.0, 11000.0, 51),
            "file_name": "visible_energy",
            "title": "Visible Energy",
            "xlabel": r"$E_{vis}$ [GeV]",
            "ylabel": "Events"
        },
        {
            "compute": compute_ht,
            "bins": np.linspace(0.0, 11000.0, 51),
            "file_name": "ht",
            "title": r"Scalar Visible Transverse Momentum",
            "xlabel": r"$H_T$ [GeV]",
            "ylabel": "Events"
        }
    ]

    labels = list(builders.keys())
    counts_by_plot = {
        plot["file_name"]: {label: np.zeros(len(plot["bins"]) - 1, dtype=np.int64) for label in labels}
        for plot in plots
    }

    for label in labels:
        for chunk in builders[label].iter_build(root_file):
            for plot in plots:
                values = plot["compute"](chunk)
                counts, _ = np.histogram(values, bins=plot["bins"])
                counts_by_plot[plot["file_name"]][label] += counts

    plot_inputs = [
        {
            "counts_list": [counts_by_plot[plot["file_name"]][label] for label in labels],
            "bins": plot["bins"],
            "title": plot["title"],
            "xlabel": plot["xlabel"],
            "ylabel": plot["ylabel"],
            "yscale": "log",
        }
        for plot in plots
    ]

    plot_overlay_histogram_counts_grid(
        plots=plot_inputs,
        labels=labels,
        output_dir=output_dir,
        filename=f"energy_distributions_{job_id}",
    )
