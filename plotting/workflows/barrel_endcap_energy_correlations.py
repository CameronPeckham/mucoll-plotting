from plotting.plotters.histograms import plot_2d_histogram_counts_grid
from plotting.readers import KINEMATIC_READERS
from plotting.reducers.barrel_endcap_energy_correlations import (
    CACHE_VERSION,
    reduce_barrel_endcap_energy_correlations,
)
from plotting.workflows.reduced_histograms import cached_reduction


def run(root_file, output_dir, job_id, theta_cut, energy_cut, max_track_pt=None, config=None):
    barrel_theta_cut = (config or {}).get("barrel_theta_cut", 40.0)
    barrel_endcap_theta_cut = (config or {}).get(
        "barrel_endcap_theta_cut",
        20.0,
    )
    result = cached_reduction(
        cache_name="barrel_endcap_energy_correlations",
        reducer=reduce_barrel_endcap_energy_correlations,
        reducer_version=CACHE_VERSION,
        root_file=root_file,
        output_dir=output_dir,
        theta_cut=theta_cut,
        energy_cut=energy_cut,
        max_track_pt=max_track_pt,
        config=config,
        extra_parameters={
            "barrel_theta_cut": barrel_theta_cut,
            "barrel_endcap_theta_cut": barrel_endcap_theta_cut,
        },
        extra_reducer_kwargs={
            "barrel_theta_cut": barrel_theta_cut,
            "barrel_endcap_theta_cut": barrel_endcap_theta_cut,
        },
    )

    plot_inputs = [
        {
            "counts": result[label]["counts"],
            "xbins": result[label]["xbins"],
            "ybins": result[label]["ybins"],
            "title": f"Barrel vs Barrel-Endcap Event Energy ({label})",
            "xlabel": r"Barrel-Endcap $E_{sum}$ [GeV]",
            "ylabel": r"Barrel $E_{sum}$ [GeV]",
            "xscale": "log",
            "yscale": "log",
            "zlabel": "Events",
            "zscale": "log",
        }
        for label in KINEMATIC_READERS
    ]

    plot_2d_histogram_counts_grid(
        plots=plot_inputs,
        output_dir=output_dir,
        filename=f"barrel_endcap_energy_correlations_{job_id}",
    )
