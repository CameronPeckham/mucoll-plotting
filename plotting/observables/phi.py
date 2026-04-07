import awkward as ak
import numpy as np


class PhiObservable:
    name = "phi"
    xlabel = r"Azimuthal angle $\phi$ [rad]"

    def compute(self, selector, root_file):
        if hasattr(selector, "load_phi"):
            phi = selector.load_phi(root_file)
            return ak.to_numpy(ak.flatten(phi))

        px, py, _ = selector.load_momentum(root_file)
        px = ak.to_numpy(ak.flatten(px))
        py = ak.to_numpy(ak.flatten(py))
        return np.arctan2(py, px)

    def default_bins(self):
        return np.linspace(-np.pi, np.pi, 51)