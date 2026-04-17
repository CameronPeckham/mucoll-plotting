import awkward as ak
import numpy as np


def compute_multiplicity(events):
    """Return a 1D array where each entry is the number of objects in one event."""
    return ak.to_numpy(ak.num(events["px"]))