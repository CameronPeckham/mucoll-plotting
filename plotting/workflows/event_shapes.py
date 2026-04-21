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
from plotting.plotters.histograms import plot_histogram, plot_overlay_histogram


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
            yscale="log"
        )
