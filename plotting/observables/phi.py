"""Compute one physics quantity from arrays returned by a selector.
"""

import awkward as ak
import numpy as np

class PhiObservable:
    name = "phi"
    xlabel = r"Azimuthal-Angle $\phi$ [rad]"

    def compute_from_px_py(self, px, py):
        px = ak.to_numpy(ak.flatten(px))
        py = ak.to_numpy(ak.flatten(py))
        return np.arctan2(py, px)
        
    def compute_from_values(self, phi):
        return ak.to_numpy(ak.flatten(phi))