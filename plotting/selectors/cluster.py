import uproot
import awkward as ak


class ClusterSelector:
    name = "cluster"
    object_label = "Clusters"

    def load_phi(self, root_file):
        with uproot.open(root_file) as f:
            return f["events"]["PandoraClusters"]["PandoraClusters.phi"].array(library="ak")

    def load_theta(self, root_file):
        with uproot.open(root_file) as f:
            return f["events"]["PandoraClusters"]["PandoraClusters.iTheta"].array(library="ak")

    def load_counts(self, root_file):
        with uproot.open(root_file) as f:
            data = f["events"]["PandoraClusters"]["PandoraClusters.type"].array(library="ak")
        return ak.to_numpy(ak.num(data))