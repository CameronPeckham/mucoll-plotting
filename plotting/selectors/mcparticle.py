import uproot
import awkward as ak
import numpy as np

from ._root_loading import load_from_root_files


class MCParticleFinalStateSelector:
    name = "mcparticle"
    object_label = "MCParticles"

    def __init__(self, theta_min=None, theta_max=None):
        self.theta_min = None if theta_min is None else np.radians(theta_min)
        self.theta_max = None if theta_max is None else np.radians(theta_max)

    def _mask(self, px, py, pz, status):
        mask = status == 1
        if self.theta_min is None and self.theta_max is None:
            return mask

        pt = np.sqrt(px**2 + py**2)
        theta = np.arctan2(pt, pz)
        if self.theta_min is not None:
            mask = mask & (theta >= self.theta_min)
        if self.theta_max is not None:
            mask = mask & (theta <= self.theta_max)
        return mask

    def load_momentum(self, root_file):
        def _load(single_root_file):
            with uproot.open(single_root_file) as f:
                tree = f["events"]
                px_all = tree["MCParticles"]["MCParticles.momentum.x"].array(library="ak")
                py_all = tree["MCParticles"]["MCParticles.momentum.y"].array(library="ak")
                pz_all = tree["MCParticles"]["MCParticles.momentum.z"].array(library="ak")
                status_all = tree["MCParticles"]["MCParticles.generatorStatus"].array(library="ak")

            mask = self._mask(px_all, py_all, pz_all, status_all)
            px = px_all[mask]
            py = py_all[mask]
            pz = pz_all[mask]
            return px, py, pz

        return load_from_root_files(root_file, _load)

    def load_counts(self, root_file):
        def _load(single_root_file):
            with uproot.open(single_root_file) as f:
                tree = f["events"]
                px_all = tree["MCParticles"]["MCParticles.momentum.x"].array(library="ak")
                py_all = tree["MCParticles"]["MCParticles.momentum.y"].array(library="ak")
                pz_all = tree["MCParticles"]["MCParticles.momentum.z"].array(library="ak")
                status = tree["MCParticles"]["MCParticles.generatorStatus"].array(library="ak")
            mask = self._mask(px_all, py_all, pz_all, status)
            return ak.to_numpy(ak.sum(mask, axis=1))

        return load_from_root_files(root_file, _load)
