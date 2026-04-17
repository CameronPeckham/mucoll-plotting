import awkward as ak
import numpy as np


def compute_object_energy(events):
    """Return a 1D NumPy array of object energy across all events."""
    E = events["E"]
    return ak.to_numpy(ak.flatten(E))


def compute_object_pt(events):
    """Return a 1D NumPy array of transverse momentum values across all events."""
    px = events["px"]
    py = events["py"]

    pt = np.sqrt(px**2 + py**2)
    return ak.to_numpy(ak.flatten(pt))


def compute_visible_energy(events):
    """Return a 1D NumPy array of total energy carried by objects per event."""
    E = events["E"]
    return ak.to_numpy(ak.sum(E, axis=1))


def compute_ht(events):
    """Return a 1D NumPy array of total scalar transverse momentum per event."""
    px = events["px"]
    py = events["py"]

    pt = np.sqrt(px**2 + py**2)
    return ak.to_numpy(ak.sum(pt, axis=1))