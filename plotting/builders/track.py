from .base import ObjectBuilder
import uproot
import awkward as ak
import numpy as np


class TrackBuilder(ObjectBuilder):
    """Build per-event track four-vectors from a ROOT file."""

    def _iter_four_vectors(self, root_file):
        """Yield track four-vectors for each uproot chunk."""
        with uproot.open(root_file) as f:
            tree = f["events"]

            for arrays in tree.iterate(
                expressions=[
                    "AllTracks.trackStates_begin",
                    "_AllTracks_trackStates.phi",
                    "_AllTracks_trackStates.omega",
                    "_AllTracks_trackStates.tanLambda",
                ],
                step_size=self.step_size,
                library="ak",
            ):
                trackstates_begin = arrays["AllTracks.trackStates_begin"]
                phi = arrays["_AllTracks_trackStates.phi"]
                omega = arrays["_AllTracks_trackStates.omega"]
                tanlambda = arrays["_AllTracks_trackStates.tanLambda"]

                idx = trackstates_begin + 1

                phi = phi[idx]
                omega = omega[idx]
                tanlambda = tanlambda[idx]

                pt = ak.where(omega != 0, 1.5e-3 / np.abs(omega), 0.0)

                px = pt * np.cos(phi)
                py = pt * np.sin(phi)
                pz = pt * tanlambda

                E = np.sqrt(px**2 + py**2 + pz**2)

                yield px, py, pz, E
