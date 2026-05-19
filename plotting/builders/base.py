from abc import ABC, abstractmethod
from pathlib import Path
import awkward as ak
import numpy as np


class ObjectBuilder(ABC):
    """Abstract base class for event-object builders."""

    def __init__(self, theta_cut=None, energy_cut=None, step_size="100 MB"):
        """
        Parameters
        ----------
        theta_cut : float or None
            Minimum polar angle in degrees. If None, no theta cut is applied.
        energy_cut : float or None
            Minimum energy in GeV. If None, no energy cut is applied.
        step_size : str or int
            Chunk size passed to uproot iteration.
        """
        self.theta_cut = theta_cut
        self.energy_cut = energy_cut
        self.step_size = step_size


    def build(self, path):
        """Returns jagged per-event four-vectors after applying cuts."""
        px_list, py_list, pz_list, E_list = [], [], [], []

        for events in self.iter_build(path):
            px_list.append(events["px"])
            py_list.append(events["py"])
            pz_list.append(events["pz"])
            E_list.append(events["E"])

        px = ak.concatenate(px_list, axis=0)
        py = ak.concatenate(py_list, axis=0)
        pz = ak.concatenate(pz_list, axis=0)
        E = ak.concatenate(E_list, axis=0)

        return self._package_output(px, py, pz, E)


    def iter_build(self, path):
        """Yield per-chunk four-vectors after applying cuts."""
        root_files = self._resolve_root_files(path)

        for root_file in root_files:
            for px, py, pz, E in self._iter_four_vectors(root_file):
                px, py, pz, E = self._apply_theta_cut(px, py, pz, E)
                px, py, pz, E = self._apply_energy_cut(px, py, pz, E)
                yield self._package_output(px, py, pz, E)


    def _resolve_root_files(self, path):
        """Return a sorted list of ROOT files from a file or directory path."""
        path = Path(path)

        if path.is_file():
            return [path]

        if path.is_dir():
            root_files = sorted(path.glob("*.root"))
            if not root_files:
                raise FileNotFoundError(f"No ROOT files found in directory: {path}")
            return root_files

        raise FileNotFoundError(f"Input path does not exist: {path}")


    @abstractmethod
    def _iter_four_vectors(self, root_file):
        """Yield jagged arrays of momentum components and energy."""
        pass


    def _compute_theta(self, px, py, pz):
        """Compute polar angle theta from momentum components."""
        pt = np.sqrt(px**2 + py**2)
        return np.degrees(np.arctan2(pt, pz))


    def _apply_theta_cut(self, px, py, pz, E):
        """Apply theta cuts to momentum and energy arrays."""
        if self.theta_cut is None:
            return px, py, pz, E

        theta = self._compute_theta(px, py, pz)
        theta_min = self.theta_cut
        theta_max = 180 - self.theta_cut
        mask = (theta >= theta_min) & (theta <= theta_max)

        return px[mask], py[mask], pz[mask], E[mask]


    def _apply_energy_cut(self, px, py, pz, E):
        """Apply energy cuts to momentum and energy arrays."""
        if self.energy_cut is None:
            return px, py, pz, E
        
        mask = (E >= self.energy_cut)

        return px[mask], py[mask], pz[mask], E[mask]


    def _package_output(self, px, py, pz, E):
        """Package the result into a jagged four-vector format."""
        return ak.zip({"px": px, "py": py, "pz": pz, "E": E})
