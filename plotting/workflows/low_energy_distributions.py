from plotting.plotters.histograms import plot_overlay_histogram_counts_grid
from plotting.readers import KINEMATIC_READERS
from plotting.reducers.energy_distributions import reduce_energy_distributions
from plotting.workflows.energy_distributions import REDUCER_VERSION
from plotting.workflows.reduced_histograms import cached_reduction


def run(root_file, output_dir, job_id, theta_cut, energy_cut, max_track_pt=None, config=None):
    zero_suppress_visible_energy = (config or {}).get(
        "zero_suppress_visible_energy",
        False,
    )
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
        extra_parameters={
            "zero_suppress_visible_energy": zero_suppress_visible_energy,
        },
        extra_reducer_kwargs={
            "zero_suppress_visible_energy": zero_suppress_visible_energy,
        },
    )
    labels = list(KINEMATIC_READERS)
    visible_energy = result["visible_energy"]

    plot = {
        "counts_list": [
            visible_energy["low_counts"][label]
            for label in labels
        ],
        "bins": visible_energy["low_bins"],
        "title": "Low-Energy Visible Energy",
        "xlabel": r"$E_{vis}$ [GeV]",
        "ylabel": "Events",
        "xscale": "log" if zero_suppress_visible_energy else "symlog",
        "yscale": "log",
    }
    if not zero_suppress_visible_energy:
        plot["xscale_kwargs"] = {"linthresh": 1.0}

    plot_overlay_histogram_counts_grid(
        plots=[plot],
        labels=labels,
        output_dir=output_dir,
        filename=f"low_energy_distributions_{job_id}",
    )
