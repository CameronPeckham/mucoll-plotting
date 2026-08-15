"""Accumulate batches of interpreted objects into fixed-bin histograms."""

import awkward as ak
import numpy as np


def update_histograms(collection, histograms, specs):
    """Reduce each requested field and add its batch counts in place."""
    for name, hist in histograms.items():
        spec = specs[name]
        type = spec["type"]
        field = spec["field"]

        # Object histograms flatten across events; the other modes retain one
        # scalar per event before handing values to NumPy.
        if type == "object":
            values = ak.to_numpy(ak.flatten(collection[field], axis=None))
            
        elif type == "event_sum":
            values = ak.to_numpy(ak.sum(collection[field], axis=1))

        elif type == "multiplicity":
            values = ak.to_numpy(ak.num(collection[field], axis=1))

        elif type == "event_shape":
            values = np.asarray(collection[field])
        
        hist["counts"] += np.histogram(values, bins=spec["bins"])[0]
