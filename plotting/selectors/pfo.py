import uproot
import awkward as ak

from ._root_loading import load_from_root_files


class PFOSelector:
    name = "pfo"
    object_label = "PFOs"

    def load_momentum(self, root_file):
        def _load(single_root_file):
            with uproot.open(single_root_file) as f:
                tree = f["events"]
                px = tree["PandoraPFOs"]["PandoraPFOs.momentum.x"].array(library="ak")
                py = tree["PandoraPFOs"]["PandoraPFOs.momentum.y"].array(library="ak")
                pz = tree["PandoraPFOs"]["PandoraPFOs.momentum.z"].array(library="ak")
            return px, py, pz

        return load_from_root_files(root_file, _load)
    
    def load_counts(self, root_file):
        def _load(single_root_file):
            with uproot.open(single_root_file) as f:
                pdg = f["events"]["PandoraPFOs"]["PandoraPFOs.PDG"].array(library="ak")
            return ak.to_numpy(ak.num(pdg))

        return load_from_root_files(root_file, _load)
