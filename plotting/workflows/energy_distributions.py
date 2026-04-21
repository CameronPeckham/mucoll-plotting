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
            "compute": compute_object_energy,
            "bins": np.linspace(0.0, 500.0, 51),
            "file_name": "object_energy",
            "title": "Object Energy Distribution",
            "xlabel": "Energy [GeV]",
            "ylabel": "Objects"
        },
        {
            "compute": compute_object_pt,
            "bins": np.linspace(0.0, 500.0, 51),
            "file_name": "object_pt",
            "title": "Object Transverse Momentum Distribution",
            "xlabel": r"$p_T$ [GeV]",
            "ylabel": "Objects"
        },
        {
            "compute": compute_visible_energy,
            "bins": np.linspace(0.0, 5000.0, 51),
            "file_name": "visible_energy",
            "title": "Visible Energy Distribution",
            "xlabel": "Visible Energy [GeV]",
            "ylabel": "Events"
        },
        {
            "compute": compute_ht,
            "bins": np.linspace(0.0, 5000.0, 51),
            "file_name": "ht",
            "title": r"$H_T$ Distribution",
            "xlabel": r"$H_T$ [GeV]",
            "ylabel": "Events"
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
            ylabel=plot["ylabel"],
            yscale="log"
        )