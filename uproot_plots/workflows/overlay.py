"""Overlay common distributions for MC particles, tracks, clusters, and PFOs."""

from uproot_plots.build import HISTOGRAM_SPECS
from uproot_plots.build import build_histograms
from uproot_plots.update import update_histograms

from uproot_plots.readers.cluster import cluster_reader
from uproot_plots.readers.mcparticle import mcparticle_reader
from uproot_plots.readers.pfo import pfo_reader
from uproot_plots.readers.track import track_reader

from uproot_plots.interpreters.cluster import interpret_clusters
from uproot_plots.interpreters.mcparticle import interpret_mcparticles
from uproot_plots.interpreters.pfo import interpret_pfos
from uproot_plots.interpreters.track import interpret_tracks

from uproot_plots.cuts.cluster import apply_cluster_cuts
from uproot_plots.cuts.mcparticle import apply_mcparticle_cuts
from uproot_plots.cuts.pfo import apply_pfo_cuts
from uproot_plots.cuts.track import apply_track_cuts

from uproot_plots.observables.event_shapes import add_event_shapes

from uproot_plots.plotters import plot_overlay_histogram_grid


OVERLAY_HISTOGRAM_NAMES = [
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
    "one_minus_thrust",
    "sphericity",
    "aplanarity",
    "c_parameter",
    "d_parameter",
]

OVERLAY_HISTOGRAM_SPECS = {name: HISTOGRAM_SPECS[name] for name in OVERLAY_HISTOGRAM_NAMES}


def run(config):
    """Execute the collection-overlay workflow described by ``config``."""

    input_dir = config["input_dir"]
    output_dir = config["output_dir"]
    job_id = config["job_id"]
    step_size = config["step_size"]
    min_theta = config["min_theta"]
    max_theta = config["max_theta"]
    min_obj_energy = config["min_obj_energy"]
    min_event_energy = config["min_event_energy"]
    neutrino_cut = config["neutrino_cut"]
    track_state_location = config["track_state_location"]
    track_max_holes = config["track_max_holes"]
    track_max_reduced_chi2 = config["track_max_reduced_chi2"]
    track_min_hits = config["track_min_hits"]

    # Collections are accumulated independently because readers have
    # different available branches.
    histograms = {
        "MC particle": build_histograms(OVERLAY_HISTOGRAM_SPECS),
        "Track": build_histograms(OVERLAY_HISTOGRAM_SPECS),
        "Cluster": build_histograms(OVERLAY_HISTOGRAM_SPECS),
        "PFO": build_histograms(OVERLAY_HISTOGRAM_SPECS)
    }

    # Each collection follows the same read -> interpret -> cut ->
    # histogram pipeline while keeping memory bounded by step_size.
    for raw_mcparticles in mcparticle_reader(input_dir, step_size):
        mcparticles = interpret_mcparticles(raw_mcparticles)
        selected_mcparticles = apply_mcparticle_cuts(
            mcparticles, 
            min_theta,
            max_theta,
            min_obj_energy,
            min_event_energy,
            neutrino_cut
        )
        selected_mcparticles = add_event_shapes(selected_mcparticles)
        update_histograms(selected_mcparticles, histograms["MC particle"], OVERLAY_HISTOGRAM_SPECS)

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
            track_min_hits
        )
        selected_tracks = add_event_shapes(selected_tracks)
        update_histograms(selected_tracks, histograms["Track"], OVERLAY_HISTOGRAM_SPECS)

    for raw_clusters in cluster_reader(input_dir, step_size):
        clusters = interpret_clusters(raw_clusters)
        selected_clusters = apply_cluster_cuts(
            clusters, 
            min_theta,
            max_theta,
            min_obj_energy,
            min_event_energy
        )
        selected_clusters = add_event_shapes(selected_clusters)
        update_histograms(selected_clusters, histograms["Cluster"], OVERLAY_HISTOGRAM_SPECS)

    for raw_pfos in pfo_reader(input_dir, step_size):
        pfos = interpret_pfos(raw_pfos)
        selected_pfos = apply_pfo_cuts(
            pfos, 
            min_theta,
            max_theta,
            min_obj_energy,
            min_event_energy
        )
        selected_pfos = add_event_shapes(selected_pfos)
        update_histograms(selected_pfos, histograms["PFO"], OVERLAY_HISTOGRAM_SPECS)

    # --- event-shape distributions ---
    plot_overlay_histogram_grid(
        histograms=histograms,
        specs=OVERLAY_HISTOGRAM_SPECS,
        names=["one_minus_thrust", "sphericity", "aplanarity", "c_parameter", "d_parameter"],
        output_dir=output_dir,
        filename=f"event_shape_distributions_{job_id}"
    )

    # --- energy-related distributions ---
    plot_overlay_histogram_grid(
        histograms=histograms,
        specs=OVERLAY_HISTOGRAM_SPECS,
        names=["obj_energy", "obj_pt", "event_energy", "event_pt",
               "obj_energy_log", "obj_pt_log", "event_energy_log", "event_pt_log"],
        output_dir=output_dir,
        filename=f"energy_distributions_{job_id}"
    )

    # --- angular distributions ---
    plot_overlay_histogram_grid(
        histograms=histograms,
        specs=OVERLAY_HISTOGRAM_SPECS,
        names=["theta", "phi"],
        output_dir=output_dir,
        filename=f"angle_distributions_{job_id}"
    )

    # --- multiplicity ---
    plot_overlay_histogram_grid(
        histograms=histograms,
        specs=OVERLAY_HISTOGRAM_SPECS,
        names=["multiplicity"],
        output_dir=output_dir,
        filename=f"multiplicity_{job_id}"
    )
