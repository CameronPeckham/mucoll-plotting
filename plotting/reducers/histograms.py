import awkward as ak
import numpy as np


def histogram_objects(values, bins):
    flat_values = ak.to_numpy(ak.flatten(values))
    return np.histogram(flat_values, bins=bins)[0].astype(np.int64)


def histogram_events(values, bins):
    values = ak.to_numpy(values)
    return np.histogram(values, bins=bins)[0].astype(np.int64)