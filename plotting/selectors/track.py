import uproot
import awkward as ak


class TrackSelector:
    name = "track"
    object_label = "Tracks"

    def load_phi(self, root_file):
        with uproot.open(root_file) as f:
            tree = f["events"]
            begin = tree["AllTracks.trackStates_begin"].array(library="ak")
            phi_all = tree["_AllTracks_trackStates.phi"].array(library="ak")
        return phi_all[begin + 1]

    def load_tanlambda(self, root_file):
        with uproot.open(root_file) as f:
            tree = f["events"]
            begin = tree["AllTracks.trackStates_begin"].array(library="ak")
            tanlambda_all = tree["_AllTracks_trackStates.tanLambda"].array(library="ak")
        return tanlambda_all[begin + 1]

    def load_counts(self, root_file):
        with uproot.open(root_file) as f:
            data = f["events"]["AllTracks"]["AllTracks.type"].array(library="ak")
        return ak.to_numpy(ak.num(data))