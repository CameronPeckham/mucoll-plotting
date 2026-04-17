from .base import ObjectBuilder
import uproot
import awkward as ak
import numpy as np

class ClusterBuilder(ObjectBuilder):
    """Build per-event cluster four-vectors (m = 0) from a ROOT file."""
    
    def _load_four_vectors(self, root_file):
        """Load jagged arrays of cluster momentum components and energy."""
        with uproot.open(root_file) as f:
            tree = f["events"]

            x = tree["PandoraClusters.position.x"].array(library="ak")
            y = tree["PandoraClusters.position.y"].array(library="ak")
            z = tree["PandoraClusters.position.z"].array(library="ak")
            E = tree["PandoraClusters.energy"].array(library="ak")

        # Assume m = 0
        p = E
        r = np.sqrt(x**2 + y**2 + z**2)

        # Avoid division by zero at origin
        px = ak.where(r > 0, p * x / r, 0.0)
        py = ak.where(r > 0, p * y / r, 0.0)
        pz = ak.where(r > 0, p * z / r, 0.0)

        return px, py, pz, E