import numpy as np

from plotting.builders.cluster import ClusterBuilder
from plotting.builders.mcparticle import MCParticleBuilder
from plotting.builders.pfo import PFOBuilder
# from plotting.builders.track import TrackBuilder

from plotting.observables.energy import (
    compute_object_energy,
    compute_object_pt,
    compute_visible_energy,
    compute_ht,
)
from plotting.plotters.histograms import plot_histogram, plot_overlay_histogram


def run(root_file, output_dir, job_id, theta_cut):
    collections = {
        # "Track": TrackBuilder(theta_cut=theta_cut).build(root_file),
        "Cluster": ClusterBuilder(theta_cut=theta_cut).build(root_file),
        "PFO": PFOBuilder(theta_cut=theta_cut).build(root_file),
        "MCParticle": MCParticleBuilder(theta_cut=theta_cut).build(root_file),
    }

    plot_specs = [
        {
            "compute": compute_object_energy,
            "name": "object_energy",
            "bins": np.linspace(0.0, 500.0, 51),
            "xlabel": "Energy [GeV]",
            "ylabel": "Objects",
            "title": "Object Energy Distribution",
        },
        {
            "compute": compute_object_pt,
            "name": "object_pt",
            "bins": np.linspace(0.0, 500.0, 51),
            "xlabel": r"$p_T$ [GeV]",
            "ylabel": "Objects",
            "title": "Object Transverse Momentum Distribution",
        },
        {
            "compute": compute_visible_energy,
            "name": "visible_energy",
            "bins": np.linspace(0.0, 5000.0, 51),
            "xlabel": "Visible Energy [GeV]",
            "ylabel": "Events",
            "title": "Visible Energy Distribution",
        },
        {
            "compute": compute_ht,
            "name": "ht",
            "bins": np.linspace(0.0, 5000.0, 51),
            "xlabel": r"$H_T$ [GeV]",
            "ylabel": "Events",
            "title": r"$H_T$ Distribution",
        },
    ]

    for spec in plot_specs:
        compute_function = spec["compute"]
        observable_name = spec["name"]
        bins = spec["bins"]
        xlabel = spec["xlabel"]
        ylabel = spec["ylabel"]
        title = spec["title"]

        values_by_collection = {
            collection_name: compute_function(collection_events)
            for collection_name, collection_events in collections.items()
        }

        for collection_name, values in values_by_collection.items():
            plot_histogram(
                values=values,
                bins=bins,
                output_dir=output_dir,
                filename=f"{collection_name.lower()}_{observable_name}_{job_id}",
                title=f"{collection_name} {title}",
                xlabel=xlabel,
                ylabel=ylabel,
                yscale="log",
            )

        plot_overlay_histogram(
            series_list=[
                values_by_collection["PFO"],
                values_by_collection["MCParticle"],
            ],
            labels=["PFO", "MCParticle"],
            bins=bins,
            output_dir=output_dir,
            filename=f"pfo_vs_mcparticle_{observable_name}_{job_id}",
            title=f"PFO vs. MCParticle {title}",
            xlabel=xlabel,
            ylabel=ylabel,
            yscale="log",
        )