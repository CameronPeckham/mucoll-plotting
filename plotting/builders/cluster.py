from .base import ObjectBuilder
import uproot
import awkward as ak
import numpy as np


class ClusterBuilder(ObjectBuilder):
    """Build per-event cluster four-vectors (m = 0) from a ROOT file."""

    def _iter_four_vectors(self, root_file):
        """Yield cluster four-vectors for each uproot chunk."""
        with uproot.open(root_file) as f:
            tree = f["events"]

            for arrays in tree.iterate(
                expressions=[
                    "PandoraClusters.position.x",
                    "PandoraClusters.position.y",
                    "PandoraClusters.position.z",
                    "PandoraClusters.energy",
                ],
                step_size=self.step_size,
                library="ak",
            ):
                x = arrays["PandoraClusters.position.x"]
                y = arrays["PandoraClusters.position.y"]
                z = arrays["PandoraClusters.position.z"]
                E = arrays["PandoraClusters.energy"]

                p = E
                r = np.sqrt(x**2 + y**2 + z**2)

                px = ak.where(r > 0, p * x / r, 0.0)
                py = ak.where(r > 0, p * y / r, 0.0)
                pz = ak.where(r > 0, p * z / r, 0.0)

                yield px, py, pz, E
