from plotting.plotters.histograms import plot_2d_histogram_counts_grid
from plotting.readers import KINEMATIC_READERS
from plotting.reducers.event_shape_energy_correlations import (
    CACHE_VERSION,
    LOW_EVENT_SHAPE_MIN,
    reduce_event_shape_analysis,
)
from plotting.workflows.event_shape_energy_correlations import (
    PLOTS,
    _filename_label,
)
from plotting.workflows.reduced_histograms import cached_reduction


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

    for label in KINEMATIC_READERS:
        plot_inputs = [
            {
                "counts": result[name]["low_energy_counts"][label],
                "xbins": result[name]["low_energy_shape_bins"],
                "ybins": result[name]["low_energy_bins"],
                "title": f"{plot['title']} ({label}, Detail)",
                "xlabel": plot["xlabel"],
                "ylabel": r"$E_{vis}$ [GeV]",
                "zlabel": "Events",
                "zscale": "log",
                "xscale": "symlog",
                "xscale_kwargs": {"linthresh": LOW_EVENT_SHAPE_MIN},
            }
            for name, plot in PLOTS.items()
        ]

        plot_2d_histogram_counts_grid(
            plots=plot_inputs,
            output_dir=output_dir,
            filename=(
                "event_shape_visible_energy_detail_correlations_"
                f"{_filename_label(label)}_{job_id}"
            ),
        )
