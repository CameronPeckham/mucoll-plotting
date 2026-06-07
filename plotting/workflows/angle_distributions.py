from plotting.plotters.histograms import plot_overlay_histogram_counts_grid
from plotting.readers import KINEMATIC_READERS
from plotting.reducers.angle_distributions import reduce_angle_distributions
from plotting.workflows.reduced_histograms import cached_reduction


REDUCER_VERSION = 1

PLOTS = {
    "theta": {
        "title": "Polar Angle",
        "xlabel": r"$\theta$ [deg]",
    },
    "phi": {
        "title": "Azimuthal Angle",
        "xlabel": r"$\phi$ [deg]",
    },
}


def run(root_file, output_dir, job_id, theta_cut, energy_cut, max_track_pt=None, config=None):
    result = cached_reduction(
        cache_name="angle_distributions",
        reducer=reduce_angle_distributions,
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
                result[name]["counts"][label]
                for label in labels
            ],
            "bins": result[name]["bins"],
            "title": plot["title"],
            "xlabel": plot["xlabel"],
            "ylabel": "Objects",
        }
        for name, plot in PLOTS.items()
    ]

    plot_overlay_histogram_counts_grid(
        plots=plot_inputs,
        labels=labels,
        output_dir=output_dir,
        filename=f"angle_distributions_{job_id}",
    )
