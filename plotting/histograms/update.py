import awkward as ak
import numpy as np


def update_histograms(collection, histograms, specs):
    for name, hist in histograms.items():
        spec = specs[name]
        type = spec["type"]
        field = spec["field"]

        if type == "object":
            values = ak.to_numpy(ak.flatten(collection[field], axis=None))
            
        elif type == "event_sum":
            values = ak.to_numpy(ak.sum(collection[field], axis=1))

        elif type == "multiplicity":
            values = ak.to_numpy(ak.num(collection[field], axis=1))

        elif type == "event_shape":
            values = np.asarray(collection[field])
        
        hist["counts"] += np.histogram(values, bins=spec["bins"])[0]
