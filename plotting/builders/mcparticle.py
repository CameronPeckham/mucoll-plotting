from .base import ObjectBuilder
import uproot
import awkward as ak
import numpy as np

class MCParticleBuilder(ObjectBuilder):
    """Build per-event final-state MCParticle four-vectors from a ROOT file."""

    def _load_four_vectors(self, root_file):
        """Load jagged arrays of final-state MCParticle momentum components and energy."""
        with uproot.open(root_file) as f:
            tree = f["events"]
            
            px = tree["MCParticles.momentum.x"].array(library="ak")
            py = tree["MCParticles.momentum.y"].array(library="ak")
            pz = tree["MCParticles.momentum.z"].array(library="ak")
            m = tree["MCParticles.mass"].array(library="ak")
            generator_status = tree["MCParticles.generatorStatus"].array(library="ak")

        E = np.sqrt(px**2 + py**2 + pz**2 + m**2)
        final_state = (generator_status == 1)

        return px[final_state], py[final_state], pz[final_state], E[final_state]