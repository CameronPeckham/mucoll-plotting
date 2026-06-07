from plotting.plotters.histograms import plot_2d_histogram_counts_grid
from plotting.reducers.track_parameter_correlations import (
    reduce_track_parameter_correlations,
)
from plotting.workflows.reduced_histograms import cached_reduction


REDUCER_VERSION = 1

PLOTS = {
    "omega_energy": {
        "title": "Track Absolute Curvature vs Energy",
        "ylabel": r"$E$ [GeV]",
    },
    "omega_pt": {
        "title": "Track Absolute Curvature vs Transverse Momentum",
        "ylabel": r"$p_T$ [GeV]",
    },
}


def run(root_file, output_dir, job_id, theta_cut, energy_cut, max_track_pt=None, config=None):
    result = cached_reduction(
        cache_name="track_parameter_correlations",
        reducer=reduce_track_parameter_correlations,
        reducer_version=REDUCER_VERSION,
        root_file=root_file,
        output_dir=output_dir,
        theta_cut=theta_cut,
        energy_cut=energy_cut,
        max_track_pt=max_track_pt,
        config=config,
    )

    plot_inputs = [
        {
            "counts": result[name]["counts"],
            "xbins": result[name]["xbins"],
            "ybins": result[name]["ybins"],
            "title": plot["title"],
            "xlabel": r"$|\omega|$ [mm$^{-1}$]",
            "ylabel": plot["ylabel"],
            "xscale": "log",
            "zlabel": "Tracks",
            "zscale": "log",
        }
        for name, plot in PLOTS.items()
    ]

    plot_2d_histogram_counts_grid(
        plots=plot_inputs,
        output_dir=output_dir,
        filename=f"track_parameter_correlations_{job_id}",
    )
