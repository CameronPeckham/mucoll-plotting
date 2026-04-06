"""Read one detector or truth-level collection from an EDM4hep ROOT file.

This selector isolates the branch names for `track_selector` so branch access stays in one place.
Workflows and observables can then reuse the same selector without duplicating I/O code.
"""

import uproot


class TrackSelector:
    name = "track"

    def load_ip_trackstate_fields(self, root_file):
        with uproot.open(root_file) as f:
            tree = f["events"]
            trackstate_begin = tree["AllTracks"]["trackStates_begin"].array(library="ak")
            tanlambda_all = tree["_AllTracks_trackStates.tanLambda"].array(library="ak")
            phi_all = tree["_AllTracks_trackStates.phi"].array(library="ak")
        tanlambda = tanlambda_all[trackstate_begin + 1]
        phi = phi_all[trackstate_begin + 1]
        return tanlambda, phi

    def load_counts(self, root_file):
        with uproot.open(root_file) as f:
            return f["events"]["AllTracks"]["AllTracks.type"].array(library="ak")
