from plotting.plotters.histograms import plot_overlay_histogram_counts_grid
from plotting.readers import KINEMATIC_READERS
from plotting.reducers.energy_distributions import reduce_energy_distributions
from plotting.workflows.energy_distributions import PLOTS, REDUCER_VERSION
from plotting.workflows.reduced_histograms import cached_reduction


def run(root_file, output_dir, job_id, theta_cut, energy_cut, max_track_pt=None, config=None):
    result = cached_reduction(
        cache_name="energy_distributions",
        reducer=reduce_energy_distributions,
        reducer_version=REDUCER_VERSION,
        root_file=root_file,
        output_dir=output_dir,
        theta_cut=theta_cut,
        energy_cut=energy_cut,
        max_track_pt=max_track_pt,
        config=config,
    )
    labels = list(KINEMATIC_READERS)

    plot_inputs = [
        {
            "counts_list": [
                result[name]["detail_counts"][label]
                for label in labels
            ],
            "bins": result[name]["detail_bins"],
            "title": plot["title"],
            "xlabel": plot["xlabel"],
            "ylabel": plot["ylabel"],
            "xscale": "log",
            "yscale": "log",
        }
        for name, plot in PLOTS.items()
    ]

    plot_overlay_histogram_counts_grid(
        plots=plot_inputs,
        labels=labels,
        output_dir=output_dir,
        filename=f"energy_distributions_detail_{job_id}",
    )
