"""Read one detector or truth-level collection from an EDM4hep ROOT file.

This selector isolates the branch names for `cluster_selector` so branch access stays in one place.
Workflows and observables can then reuse the same selector without duplicating I/O code.
"""

import uproot


class ClusterSelector:
    name = "cluster"

    def load_theta(self, root_file):
        with uproot.open(root_file) as f:
            return f["events"]["PandoraClusters"]["PandoraClusters.iTheta"].array(library="ak")

    def load_phi(self, root_file):
        with uproot.open(root_file) as f:
            return f["events"]["PandoraClusters"]["PandoraClusters.phi"].array(library="ak")

    def load_counts(self, root_file):
        with uproot.open(root_file) as f:
            return f["events"]["PandoraClusters"]["PandoraClusters.type"].array(library="ak")
        