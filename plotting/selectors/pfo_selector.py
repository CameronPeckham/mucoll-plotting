"""Read one detector or truth-level collection from an EDM4hep ROOT file.

This selector isolates the branch names for `pfo_selector` so branch access stays in one place.
Workflows and observables can then reuse the same selector without duplicating I/O code.
"""

import uproot
import awkward as ak
import numpy as np


class PFOSelector:
    name = "pfo"

    def load_momentum(self, root_file):
        with uproot.open(root_file) as f:
            tree = f["events"]
            px = tree["PandoraPFOs"]["PandoraPFOs.momentum.x"].array(library="ak")
            py = tree["PandoraPFOs"]["PandoraPFOs.momentum.y"].array(library="ak")
            pz = tree["PandoraPFOs"]["PandoraPFOs.momentum.z"].array(library="ak")
        return px, py, pz
    
    def load_counts(self, root_file):
        with uproot.open(root_file) as f:
            return f["events"]["PandoraPFOs"]["PandoraPFOs.PDG"].array(library="ak")
