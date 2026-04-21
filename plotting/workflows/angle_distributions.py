import numpy as np

from plotting.builders.cluster import ClusterBuilder
from plotting.builders.mcparticle import MCParticleBuilder
from plotting.builders.pfo import PFOBuilder
from plotting.builders.track import TrackBuilder

from plotting.observables.angles import compute_theta, compute_phi
from plotting.plotters.histograms import plot_overlay_histogram


def run(root_file, output_dir, job_id, theta_cut):
    builders = {
        "PFO": PFOBuilder(theta_cut=theta_cut),
        "MCParticle": MCParticleBuilder(theta_cut=theta_cut),
        "Cluster": ClusterBuilder(theta_cut=theta_cut),
        "Track": TrackBuilder(theta_cut=theta_cut)
    }
    
    events = {label: builder.build(root_file) for label, builder in builders.items()}

    plots = [
        {
            "compute": compute_theta,
            "bins": np.linspace(0.0, 180.0, 51),
            "file_name": "theta",
            "title": "Polar Angle Distribution",
            "xlabel": r"$\theta$ [deg]"
        },
        {
            "compute": compute_phi,
            "bins": np.linspace(-180.0, 180.0, 51),
            "file_name": "phi",
            "title": "Azimuthal Angle Distribution",
            "xlabel": r"$\phi$ [deg]"
        }
    ]

    labels = list(events.keys())

    for plot in plots:
        series_list = [plot["compute"](events[label]) for label in labels]

        plot_overlay_histogram(
            series_list=series_list,
            labels=labels,
            bins=plot["bins"],
            output_dir=output_dir,
            filename=f'{plot["file_name"]}_{job_id}',
            title=plot["title"],
            xlabel=plot["xlabel"],
            ylabel="Objects"
        )