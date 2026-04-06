"""Read one detector or truth-level collection from an EDM4hep ROOT file.

This selector isolates the branch names for `mcparticle_selector` so branch access stays in one place.
Workflows and observables can then reuse the same selector without duplicating I/O code.
"""

import uproot


class MCParticleSelector:
    name = "mcparticle"

    def load_momentum(self, root_file):
        with uproot.open(root_file) as f:
            tree = f["events"]
            px = tree["MCParticles"]["MCParticles.momentum.x"].array(library="ak")
            py = tree["MCParticles"]["MCParticles.momentum.y"].array(library="ak")
            pz = tree["MCParticles"]["MCParticles.momentum.z"].array(library="ak")
            status = tree["MCParticles"]["MCParticles.generatorStatus"].array(library="ak")
        return px, py, pz, status

    def load_counts(self, root_file):
        with uproot.open(root_file) as f:
            return f["events"]["MCParticles"]["MCParticles.PDG"].array(library="ak")
