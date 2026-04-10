import uproot
import awkward as ak

from ._root_loading import load_from_root_files


class ClusterSelector:
    name = "cluster"
    object_label = "Clusters"

    def load_phi(self, root_file):
        def _load(single_root_file):
            with uproot.open(single_root_file) as f:
                return f["events"]["PandoraClusters"]["PandoraClusters.phi"].array(library="ak")

        return load_from_root_files(root_file, _load)

    def load_theta(self, root_file):
        def _load(single_root_file):
            with uproot.open(single_root_file) as f:
                return f["events"]["PandoraClusters"]["PandoraClusters.iTheta"].array(library="ak")

        return load_from_root_files(root_file, _load)

    def load_counts(self, root_file):
        def _load(single_root_file):
            with uproot.open(single_root_file) as f:
                data = f["events"]["PandoraClusters"]["PandoraClusters.type"].array(library="ak")
            return ak.to_numpy(ak.num(data))

        return load_from_root_files(root_file, _load)
