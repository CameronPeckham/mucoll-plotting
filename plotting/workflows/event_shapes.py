from plotting.plotters.histograms import plot_overlay_histogram_counts_grid
from plotting.readers import KINEMATIC_READERS
from plotting.reducers.event_shape_energy_correlations import (
    CACHE_VERSION,
    reduce_event_shape_analysis,
)
from plotting.workflows.reduced_histograms import cached_reduction


PLOTS = {
    "one_minus_thrust": {
        "title": "One Minus Thrust",
        "xlabel": r"$1 - T$",
    },
    "sphericity": {
        "title": "Sphericity",
        "xlabel": r"$S$",
    },
    "aplanarity": {
        "title": "Aplanarity",
        "xlabel": r"$A$",
    },
    "c_parameter": {
        "title": "C-Parameter",
        "xlabel": r"$C$",
    },
    "d_parameter": {
        "title": "D-Parameter",
        "xlabel": r"$D$",
    },
}


def run(root_file, output_dir, job_id, theta_cut, energy_cut, max_track_pt=None, config=None):
    result = cached_reduction(
        cache_name="event_shape_analysis",
        reducer=reduce_event_shape_analysis,
        reducer_version=CACHE_VERSION,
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
            "yscale": "log",
        }
        for name, plot in PLOTS.items()
    ]

    plot_overlay_histogram_counts_grid(
        plots=plot_inputs,
        labels=labels,
        output_dir=output_dir,
        filename=f"event_shapes_{job_id}",
    )
