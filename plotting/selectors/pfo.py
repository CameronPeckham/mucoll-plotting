import uproot
import awkward as ak
import numpy as np

from ._root_loading import load_from_root_files


class PFOSelector:
    name = "pfo"
    object_label = "PFOs"

    def __init__(self, theta_min=None, theta_max=None):
        self.theta_min = None if theta_min is None else np.radians(theta_min)
        self.theta_max = None if theta_max is None else np.radians(theta_max)

    def _mask(self, px, py, pz):
        if self.theta_min is None and self.theta_max is None:
            return None

        pt = np.sqrt(px**2 + py**2)
        theta = np.arctan2(pt, pz)
        mask = ak.ones_like(theta, dtype=bool)
        if self.theta_min is not None:
            mask = mask & (theta >= self.theta_min)
        if self.theta_max is not None:
            mask = mask & (theta <= self.theta_max)
        return mask

    def load_momentum(self, root_file):
        def _load(single_root_file):
            with uproot.open(single_root_file) as f:
                tree = f["events"]
                px = tree["PandoraPFOs"]["PandoraPFOs.momentum.x"].array(library="ak")
                py = tree["PandoraPFOs"]["PandoraPFOs.momentum.y"].array(library="ak")
                pz = tree["PandoraPFOs"]["PandoraPFOs.momentum.z"].array(library="ak")

            mask = self._mask(px, py, pz)
            if mask is not None:
                px = px[mask]
                py = py[mask]
                pz = pz[mask]
            return px, py, pz

        return load_from_root_files(root_file, _load)
    
    def load_counts(self, root_file):
        def _load(single_root_file):
            with uproot.open(single_root_file) as f:
                tree = f["events"]
                px = tree["PandoraPFOs"]["PandoraPFOs.momentum.x"].array(library="ak")
                py = tree["PandoraPFOs"]["PandoraPFOs.momentum.y"].array(library="ak")
                pz = tree["PandoraPFOs"]["PandoraPFOs.momentum.z"].array(library="ak")

            mask = self._mask(px, py, pz)
            if mask is None:
                return ak.to_numpy(ak.num(px))
            return ak.to_numpy(ak.sum(mask, axis=1))

        return load_from_root_files(root_file, _load)
