import awkward as ak
import numpy as np


def compute_theta(events):
    """Return a 1D NumPy array of polar angles theta in degrees."""
    px = events["px"]
    py = events["py"]
    pz = events["pz"]

    pt = np.sqrt(px**2 + py**2)
    theta = np.degrees(np.arctan2(pt, pz))

    return ak.to_numpy(ak.flatten(theta))


def compute_phi(events):
    """Return a 1D NumPy array of azimuthal angles phi in degrees."""
    px = events["px"]
    py = events["py"]

    phi = np.degrees(np.arctan2(py, px))

    return ak.to_numpy(ak.flatten(phi))
