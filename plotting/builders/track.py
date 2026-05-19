from .base import ObjectBuilder
import uproot
import awkward as ak
import numpy as np


class TrackBuilder(ObjectBuilder):
    """Build per-event track four-vectors from a ROOT file."""

    def __init__(self, theta_cut=None, energy_cut=None, max_pt=None, step_size="100 MB"):
        super().__init__(theta_cut=theta_cut, energy_cut=energy_cut, step_size=step_size)
        if max_pt is not None and max_pt <= 0:
            raise ValueError("max_pt must be positive")

        self.max_pt = max_pt
        self.min_abs_omega = None if max_pt is None else 1.5e-3 / max_pt


    def _iter_four_vectors(self, root_file):
        """Yield track four-vectors for each uproot chunk."""
        for omega, px, py, pz, E, _ in self._iter_track_parameters(root_file):
            if self.min_abs_omega is not None:
                mask = np.abs(omega) >= self.min_abs_omega
                px, py, pz, E = px[mask], py[mask], pz[mask], E[mask]

            yield px, py, pz, E


    def iter_parameters(self, path):
        """Yield per-chunk track parameters after applying cuts."""
        root_files = self._resolve_root_files(path)

        for root_file in root_files:
            for omega, px, py, pz, E, pt in self._iter_track_parameters(root_file):
                mask = ak.ones_like(E, dtype=bool)

                if self.theta_cut is not None:
                    theta = self._compute_theta(px, py, pz)
                    theta_min = self.theta_cut
                    theta_max = 180 - self.theta_cut
                    mask = mask & (theta >= theta_min) & (theta <= theta_max)

                if self.energy_cut is not None:
                    mask = mask & (E >= self.energy_cut)

                if self.min_abs_omega is not None:
                    mask = mask & (np.abs(omega) >= self.min_abs_omega)

                yield {"omega": omega[mask], "E": E[mask], "pt": pt[mask]}


    def _iter_track_parameters(self, root_file):
        """Yield track parameters and four-vector components for each chunk."""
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

                yield omega, px, py, pz, E, pt
