from .base import ObjectBuilder
import uproot

class PFOBuilder(ObjectBuilder):
    """Build per-event PFO four-vectors from a ROOT file."""

    def _load_four_vectors(self, root_file):
        """Load jagged arrays of PFO momentum components and energy."""
        with uproot.open(root_file) as f:
            tree = f["events"]
            
            px = tree["PandoraPFOs.momentum.x"].array(library="ak")
            py = tree["PandoraPFOs.momentum.y"].array(library="ak")
            pz = tree["PandoraPFOs.momentum.z"].array(library="ak")
            E = tree["PandoraPFOs.energy"].array(library="ak")

        return px, py, pz, E