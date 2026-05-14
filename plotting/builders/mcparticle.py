from .base import ObjectBuilder
import uproot
import numpy as np


class MCParticleBuilder(ObjectBuilder):
    """Build per-event final-state MCParticle four-vectors from a ROOT file."""

    def _iter_four_vectors(self, root_file):
        """Yield final-state MCParticle four-vectors for each uproot chunk."""
        with uproot.open(root_file) as f:
            tree = f["events"]

            for arrays in tree.iterate(
                expressions=[
                    "MCParticles.momentum.x",
                    "MCParticles.momentum.y",
                    "MCParticles.momentum.z",
                    "MCParticles.mass",
                    "MCParticles.generatorStatus",
                    "MCParticles.PDG"
                ],
                step_size=self.step_size,
                library="ak",
            ):
                px = arrays["MCParticles.momentum.x"]
                py = arrays["MCParticles.momentum.y"]
                pz = arrays["MCParticles.momentum.z"]
                m = arrays["MCParticles.mass"]
                generator_status = arrays["MCParticles.generatorStatus"]
                pdg = arrays["MCParticles.PDG"]

                E = np.sqrt(px**2 + py**2 + pz**2 + m**2)
                
                final_state = generator_status == 1
                abs_pdg = np.abs(pdg)
                visible = (abs_pdg != 12) & (abs_pdg != 14) & (abs_pdg != 16)
                mask = final_state & visible

                yield px[mask], py[mask], pz[mask], E[mask]
