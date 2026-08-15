"""Produce diagnostic distributions for reconstructed-track quality."""

from plotting.histograms.build import HISTOGRAM_SPECS
from plotting.histograms.build import build_histograms
from plotting.histograms.update import update_histograms

from plotting.readers.track import track_reader
from plotting.interpreters.track import interpret_tracks
from plotting.cuts.track import apply_track_cuts

from plotting.plotters import plot_histogram_grid


TRACK_ANALYSIS_HISTOGRAM_NAMES = [
    "holes",
    "hits",
    "ndf",
    "chi2",
    "reduced_chi2"
]

TRACK_ANALYSIS_HISTOGRAM_SPECS = {name: HISTOGRAM_SPECS[name] for name in TRACK_ANALYSIS_HISTOGRAM_NAMES}


def run(config):
    """Execute the track-quality workflow described by ``config``."""

    input_dir = config["input_dir"]
    output_dir = config["output_dir"]
    job_id = config["job_id"]
    step_size = config["step_size"]
    track_state_location = config["track_state_location"]
    min_theta = config.get("min_theta")
    max_theta = config.get("max_theta")
    min_obj_energy = config.get("min_obj_energy")
    min_event_energy = config.get("min_event_energy")
    track_max_holes = config.get("track_max_holes")
    track_max_reduced_chi2 = config.get("track_max_reduced_chi2")
    track_min_hits = config.get("track_min_hits")

    track_histogram = build_histograms(TRACK_ANALYSIS_HISTOGRAM_SPECS)

    for raw_tracks in track_reader(input_dir, step_size):
        tracks = interpret_tracks(raw_tracks, track_state_location)
        selected_tracks = apply_track_cuts(
            tracks,
            min_theta,
            max_theta,
            min_obj_energy,
            min_event_energy,
            track_max_holes,
            track_max_reduced_chi2,
            track_min_hits,
        )
        update_histograms(selected_tracks, track_histogram, TRACK_ANALYSIS_HISTOGRAM_SPECS)

    # --- track quality distributions ---
    plot_histogram_grid(
        histogram=track_histogram,
        label="Track",
        specs=TRACK_ANALYSIS_HISTOGRAM_SPECS,
        names=["holes", "chi2", "ndf", "hits", "reduced_chi2"],
        output_dir=output_dir,
        filename=f"track_quality_distributions_{job_id}"
    )
