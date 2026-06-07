from plotting.plotters.histograms import plot_overlay_histogram_counts_grid
from plotting.readers import KINEMATIC_READERS
from plotting.reducers.multiplicity import CACHE_VERSION, reduce_multiplicity
from plotting.workflows.reduced_histograms import cached_reduction


def run(root_file, output_dir, job_id, theta_cut, energy_cut, max_track_pt=None, config=None):
    result = cached_reduction(
        cache_name="object_summary",
        reducer=reduce_multiplicity,
        reducer_version=CACHE_VERSION,
        root_file=root_file,
        output_dir=output_dir,
        theta_cut=theta_cut,
        energy_cut=energy_cut,
        max_track_pt=max_track_pt,
        config=config,
    )
    labels = list(KINEMATIC_READERS)
    data = result["multiplicity"]

    plot_overlay_histogram_counts_grid(
        plots=[
            {
                "counts_list": [
                    data["counts"][label]
                    for label in labels
                ],
                "bins": data["bins"],
                "title": "Object Multiplicity",
                "xlabel": "Objects per Event",
                "ylabel": "Events",
                "yscale": "log",
            }
        ],
        labels=labels,
        output_dir=output_dir,
        filename=f"multiplicity_{job_id}",
    )
