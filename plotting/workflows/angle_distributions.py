import numpy as np

from plotting.builders.cluster import ClusterBuilder
from plotting.builders.mcparticle import MCParticleBuilder
from plotting.builders.pfo import PFOBuilder
from plotting.builders.track import TrackBuilder

from plotting.observables.angles import compute_theta, compute_phi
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
            "compute": compute_theta,
            "bins": np.linspace(0.0, 180.0, 51),
            "file_name": "theta",
            "title": "Polar Angle",
            "xlabel": r"$\theta$ [deg]"
        },
        {
            "compute": compute_phi,
            "bins": np.linspace(-180.0, 180.0, 51),
            "file_name": "phi",
            "title": "Azimuthal Angle",
            "xlabel": r"$\phi$ [deg]"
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
            "ylabel": "Objects",
        }
        for plot in plots
    ]

    plot_overlay_histogram_counts_grid(
        plots=plot_inputs,
        labels=labels,
        output_dir=output_dir,
        filename=f"angle_distributions_{job_id}",
    )
