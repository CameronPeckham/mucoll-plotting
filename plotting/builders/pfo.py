from .base import ObjectBuilder
import uproot


class PFOBuilder(ObjectBuilder):
    """Build per-event PFO four-vectors from a ROOT file."""

    def _iter_four_vectors(self, root_file):
        """Yield PFO four-vectors for each uproot chunk."""
        with uproot.open(root_file) as f:
            tree = f["events"]

            for arrays in tree.iterate(
                expressions=[
                    "PandoraPFOs.momentum.x",
                    "PandoraPFOs.momentum.y",
                    "PandoraPFOs.momentum.z",
                    "PandoraPFOs.energy",
                ],
                step_size=self.step_size,
                library="ak",
            ):
                px = arrays["PandoraPFOs.momentum.x"]
                py = arrays["PandoraPFOs.momentum.y"]
                pz = arrays["PandoraPFOs.momentum.z"]
                E = arrays["PandoraPFOs.energy"]

                yield px, py, pz, E
