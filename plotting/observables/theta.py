"""Compute one physics quantity from arrays returned by a selector.
"""

import awkward as ak
import numpy as np


class ThetaObservable:
    name = "theta"
    xlabel = r"Polar angle $\theta$ [rad]"

    def compute_from_px_py_pz(self, px, py, pz):
        px = ak.to_numpy(ak.flatten(px))
        py = ak.to_numpy(ak.flatten(py))
        pz = ak.to_numpy(ak.flatten(pz))
        pT = np.sqrt(px**2 + py**2)
        return np.arctan2(pT, pz)

    def compute_from_tanlambda(self, tanlambda):
        tanlambda = ak.to_numpy(ak.flatten(tanlambda))
        return np.arctan2(1.0, tanlambda)

    def compute_from_values(self, theta):
        return ak.to_numpy(ak.flatten(theta))
