import awkward as ak
import numpy as np


class ThetaObservable:
    name = "theta"
    xlabel = r"Polar angle $\theta$ [deg]"

    def compute(self, selector, root_file):
        if hasattr(selector, "load_theta"):
            theta = selector.load_theta(root_file)
            return np.degrees(ak.to_numpy(ak.flatten(theta)))

        if hasattr(selector, "load_tanlambda"):
            tanlambda = selector.load_tanlambda(root_file)
            tanlambda = ak.to_numpy(ak.flatten(tanlambda))
            return np.degrees(np.arctan2(1.0, tanlambda))

        px, py, pz = selector.load_momentum(root_file)
        px = ak.to_numpy(ak.flatten(px))
        py = ak.to_numpy(ak.flatten(py))
        pz = ak.to_numpy(ak.flatten(pz))
        pt = np.sqrt(px**2 + py**2)
        return np.degrees(np.arctan2(pt, pz))

    def default_bins(self):
        return np.linspace(0.0, 180.0, 51)
