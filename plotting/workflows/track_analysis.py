import awkward as ak
import numpy as np

from plotting.histograms.build import HISTOGRAM_SPECS
from plotting.histograms.build import build_histograms
from plotting.histograms.update import update_histograms

from plotting.readers.track import track_reader
from plotting.interpreters.track import interpret_tracks
from plotting.cuts.track import apply_track_cuts

from plotting.plotters import plot_overlay_histogram_grid


TRACK_ANALYSIS_HISTOGRAM_SPECS = {
    **{
        name: HISTOGRAM_SPECS[name]
        for name in [
            "multiplicity",
            "phi",
            "theta",
            "obj_energy",
            "obj_pt",
            "event_energy",
            "event_pt",
            "obj_energy_log",
            "obj_pt_log",
            "event_energy_log",
            "event_pt_log",
        ]
    },
    "holes": {
        "type": "object",
        "field": "nholes",
        "bins": np.linspace(0, 20, 21),
        "title": "Track Holes",
        "xlabel": "Holes",
        "ylabel": "Tracks",
        "yscale": "log",
    },
    "chi2": {
        "type": "object",
        "field": "chi2",
        "bins": np.concatenate(([0.0], np.geomspace(1.0e-3, 1.0e4, 71))),
        "title": r"Track $\chi^2$",
        "xlabel": r"$\chi^2$",
        "ylabel": "Tracks",
        "xscale": "log",
        "yscale": "log",
    },
    "ndf": {
        "type": "object",
        "field": "ndf",
        "bins": np.linspace(0, 200, 51),
        "title": "Track NDF",
        "xlabel": "NDF",
        "ylabel": "Tracks",
        "yscale": "log",
    },
    "hits": {
        "type": "object",
        "field": "nhits",
        "bins": np.linspace(0, 100, 51),
        "title": "Track Hits",
        "xlabel": "Hits",
        "ylabel": "Tracks",
        "yscale": "log",
    },
    "reduced_chi2": {
        "type": "object",
        "field": "reduced_chi2",
        "bins": np.concatenate(([0.0], np.geomspace(1.0e-3, 1.0e4, 71))),
        "title": r"Track Reduced $\chi^2$",
        "xlabel": r"$\chi^2 / \mathrm{NDF}$",
        "ylabel": "Tracks",
        "xscale": "log",
        "yscale": "log",
    },
}


def add_track_quality_observables(tracks):
    tracks["reduced_chi2"] = ak.where(
        tracks["ndf"] > 0,
        tracks["chi2"] / tracks["ndf"],
        np.inf,
    )
    return tracks


def run(config):

    input_dir = config["input_dir"]
    output_dir = config["output_dir"]
    job_id = config["job_id"]
    step_size = config["step_size"]
    track_state_location = config["track_state_location"]
    apply_cuts = config.get("track_analysis_apply_cuts", True)

    min_theta = config.get("min_theta")
    max_theta = config.get("max_theta")
    min_obj_energy = config.get("min_obj_energy")
    min_event_energy = config.get("min_event_energy")
    track_max_holes = config.get("track_max_holes")
    track_max_reduced_chi2 = config.get("track_max_reduced_chi2")
    track_min_hits = config.get("track_min_hits")

    histograms = {
        "Track": build_histograms(TRACK_ANALYSIS_HISTOGRAM_SPECS)
    }

    for raw_tracks in track_reader(input_dir, step_size):
        tracks = interpret_tracks(raw_tracks, track_state_location)
        if apply_cuts:
            tracks = apply_track_cuts(
                tracks,
                min_theta,
                max_theta,
                min_obj_energy,
                min_event_energy,
                track_max_holes,
                track_max_reduced_chi2,
                track_min_hits,
            )
        tracks = add_track_quality_observables(tracks)
        update_histograms(tracks, histograms["Track"], TRACK_ANALYSIS_HISTOGRAM_SPECS)

    plot_overlay_histogram_grid(
        histograms=histograms,
        specs=TRACK_ANALYSIS_HISTOGRAM_SPECS,
        names=["obj_energy", "obj_pt", "event_energy", "event_pt",
               "obj_energy_log", "obj_pt_log", "event_energy_log", "event_pt_log"],
        output_dir=output_dir,
        filename=f"track_energy_distributions_{job_id}"
    )

    plot_overlay_histogram_grid(
        histograms=histograms,
        specs=TRACK_ANALYSIS_HISTOGRAM_SPECS,
        names=["theta", "phi"],
        output_dir=output_dir,
        filename=f"track_angle_distributions_{job_id}"
    )

    plot_overlay_histogram_grid(
        histograms=histograms,
        specs=TRACK_ANALYSIS_HISTOGRAM_SPECS,
        names=["multiplicity"],
        output_dir=output_dir,
        filename=f"track_multiplicity_{job_id}"
    )

    plot_overlay_histogram_grid(
        histograms=histograms,
        specs=TRACK_ANALYSIS_HISTOGRAM_SPECS,
        names=["holes", "chi2", "ndf", "hits", "reduced_chi2"],
        output_dir=output_dir,
        filename=f"track_quality_distributions_{job_id}"
    )
