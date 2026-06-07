from plotting.plotters.histograms import plot_2d_histogram_counts_grid
from plotting.readers import KINEMATIC_READERS
from plotting.reducers.event_shape_energy_correlations import (
    CACHE_VERSION,
    reduce_event_shape_analysis,
)
from plotting.workflows.reduced_histograms import cached_reduction


PLOTS = {
    "one_minus_thrust": {
        "title": "One Minus Thrust vs Visible Energy",
        "xlabel": r"$1 - T$",
    },
    "sphericity": {
        "title": "Sphericity vs Visible Energy",
        "xlabel": r"$S$",
    },
    "aplanarity": {
        "title": "Aplanarity vs Visible Energy",
        "xlabel": r"$A$",
    },
    "c_parameter": {
        "title": "C-Parameter vs Visible Energy",
        "xlabel": r"$C$",
    },
    "d_parameter": {
        "title": "D-Parameter vs Visible Energy",
        "xlabel": r"$D$",
    },
}


def _filename_label(label):
    return label.lower().replace(" ", "_")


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
                "counts": result[name]["energy_counts"][label],
                "xbins": result[name]["bins"],
                "ybins": result[name]["energy_bins"],
                "title": f"{plot['title']} ({label})",
                "xlabel": plot["xlabel"],
                "ylabel": r"$E_{vis}$ [GeV]",
                "zlabel": "Events",
                "zscale": "log",
            }
            for name, plot in PLOTS.items()
        ]

        plot_2d_histogram_counts_grid(
            plots=plot_inputs,
            output_dir=output_dir,
            filename=(
                "event_shape_energy_correlations_"
                f"{_filename_label(label)}_{job_id}"
            ),
        )
