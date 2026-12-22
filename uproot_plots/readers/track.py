"""Stream reconstructed track and track-state branches from EDM4hep ROOT files."""

import uproot


def track_reader(reco_dir, step_size):
    """Yield the track fields needed for kinematics and quality selections."""
    expressions = [
        "AllTracks.trackStates_begin",
        "AllTracks.trackStates_end",
        "AllTracks.chi2",
        "AllTracks.ndf",
        "AllTracks.Nholes",
        "AllTracks.trackerHits_begin",
        "AllTracks.trackerHits_end",
        "_AllTracks_trackStates.phi",
        "_AllTracks_trackStates.tanLambda",
        "_AllTracks_trackStates.omega",
        "_AllTracks_trackStates.D0",
        "_AllTracks_trackStates.Z0",
        "_AllTracks_trackStates.location",
        "SiTracks_objIdx.index"
    ]

    # AllTracks and _AllTracks_trackStates use separate index spaces; the
    # interpreter resolves their relationship after each batch is loaded.
    for batch in uproot.iterate(f"{reco_dir}/*.root:events", expressions, step_size=step_size, library="ak"):
        yield {
            "track_states_begin": batch["AllTracks.trackStates_begin"],
            "track_states_end": batch["AllTracks.trackStates_end"],
            "chi2": batch["AllTracks.chi2"],
            "ndf": batch["AllTracks.ndf"],
            "nholes": batch["AllTracks.Nholes"],
            "tracker_hits_begin": batch["AllTracks.trackerHits_begin"],
            "tracker_hits_end": batch["AllTracks.trackerHits_end"],
            "phi": batch["_AllTracks_trackStates.phi"],
            "tan_lambda": batch["_AllTracks_trackStates.tanLambda"],
            "omega": batch["_AllTracks_trackStates.omega"],
            "d0": batch["_AllTracks_trackStates.D0"],
            "z0": batch["_AllTracks_trackStates.Z0"],
            "locations": batch["_AllTracks_trackStates.location"],
            "si_tracks_index": batch["SiTracks_objIdx.index"]
        }
