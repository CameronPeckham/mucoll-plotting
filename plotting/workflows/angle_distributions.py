import numpy as np

from plotting.builders.cluster import ClusterBuilder
from plotting.builders.mcparticle import MCParticleBuilder
from plotting.builders.pfo import PFOBuilder
# from plotting.builders.track import TrackBuilder

from plotting.observables.angles import compute_theta, compute_phi
from plotting.plotters.histograms import plot_histogram


def run(root_file, output_dir, job_id, theta_cut):
    theta_bins = np.linspace(0.0, 180.0, 51)
    phi_bins = np.linspace(-180.0, 180.0, 51)
    
    builders = [
        # ("Track", TrackBuilder(theta_cut=theta_cut)),
        ("Cluster", ClusterBuilder(theta_cut=theta_cut)),
        ("PFO", PFOBuilder(theta_cut=theta_cut)),
        ("MCParticle", MCParticleBuilder(theta_cut=theta_cut)),
    ]

    for name, builder in builders:
        events = builder.build(root_file)

        theta = compute_theta(events)
        plot_histogram(
            values=theta,
            bins=theta_bins,
            output_dir=output_dir,
            filename=f"{name.lower()}_theta_{job_id}",
            title=f"{name} Polar Angle Distribution",
            xlabel=r"$\theta$ [deg]",
            ylabel=f"{name}s",
        )

        phi = compute_phi(events)
        plot_histogram(
            values=phi,
            bins=phi_bins,
            output_dir=output_dir,
            filename=f"{name.lower()}_phi_{job_id}",
            title=f"{name} Azimuthal Angle Distribution",
            xlabel=r"$\phi$ [deg]",
            ylabel=f"{name}s",
        )
