import numpy as np

from plotting.builders.cluster import ClusterBuilder
from plotting.observables.thrust import compute_one_minus_thrust
from plotting.observables.sphericity import (
    compute_sphericity,
    compute_aplanarity,
    compute_c_parameter,
    compute_d_parameter,
)
from plotting.plotters.histograms import plot_histogram


def run(root_file, output_dir, job_id, theta_cut):
    cluster_events = ClusterBuilder(theta_cut=theta_cut).build(root_file)

    plots = [
        (
            compute_one_minus_thrust,
            np.linspace(0.0, 0.5, 51),
            "one_minus_thrust",
            r"$1 - T$",
            "One Minus Thrust",
        ),
        (
            compute_sphericity,
            np.linspace(0.0, 1.0, 51),
            "sphericity",
            r"$S$",
            "Sphericity",
        ),
        (
            compute_aplanarity,
            np.linspace(0.0, 0.5, 51),
            "aplanarity",
            r"$A$",
            "Aplanarity",
        ),
        (
            compute_c_parameter,
            np.linspace(0.0, 1.0, 51),
            "c_parameter",
            r"$C$",
            "C-parameter",
        ),
        (
            compute_d_parameter,
            np.linspace(0.0, 1.0, 51),
            "d_parameter",
            r"$D$",
            "D-parameter",
        ),
    ]

    for compute_function, bins, name, xlabel, title in plots:
        cluster_values = compute_function(cluster_events)

        plot_histogram(
            values=cluster_values,
            bins=bins,
            output_dir=output_dir,
            filename=f"cluster_{name}_{job_id}",
            title=f"Cluster {title}",
            xlabel=xlabel,
            yscale="log",
        )
