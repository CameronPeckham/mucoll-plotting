import numpy as np

from plotting.builders.cluster import ClusterBuilder
from plotting.builders.mcparticle import MCParticleBuilder
from plotting.builders.pfo import PFOBuilder
from plotting.builders.track import TrackBuilder

from plotting.observables.thrust import compute_one_minus_thrust
from plotting.observables.sphericity import (
    compute_sphericity,
    compute_aplanarity,
    compute_c_parameter,
    compute_d_parameter,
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
            "compute": compute_one_minus_thrust,
            "bins": np.linspace(0.0, 0.5, 51),
            "file_name": "one_minus_thrust",
            "title": "One Minus Thrust",
            "xlabel": r"$1 - T$"
        },
        {
            "compute": compute_sphericity,
            "bins": np.linspace(0.0, 1.0, 51),
            "file_name": "sphericity",
            "title": "Sphericity",
            "xlabel": r"$S$"
        },
        {
            "compute": compute_aplanarity,
            "bins": np.linspace(0.0, 0.5, 51),
            "file_name": "aplanarity",
            "title": "Aplanarity",
            "xlabel": r"$A$"
        },
        {
            "compute": compute_c_parameter,
            "bins": np.linspace(0.0, 1.0, 51),
            "file_name": "c_parameter",
            "title": "C-Parameter",
            "xlabel": r"$C$"
        },
        {
            "compute": compute_d_parameter,
            "bins": np.linspace(0.0, 1.0, 51),
            "file_name": "d_parameter",
            "title": "D-Parameter",
            "xlabel": r"$D$"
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
            "yscale": "log",
        }
        for plot in plots
    ]

    plot_overlay_histogram_counts_grid(
        plots=plot_inputs,
        labels=labels,
        output_dir=output_dir,
        filename=f"event_shapes_{job_id}",
    )
