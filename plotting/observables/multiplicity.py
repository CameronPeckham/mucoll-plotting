"""Compute one physics quantity from arrays returned by a selector.
"""

import awkward as ak
import numpy as np


class MultiplicityObservable:
    name = "multiplicity"

    def compute(self, jagged_collection):
        return ak.to_numpy(ak.num(jagged_collection))
