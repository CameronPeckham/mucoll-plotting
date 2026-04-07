import awkward as ak
import numpy as np


class LinearizedSphericityTensor:
    """
    Compute the linearised 3D and transverse sphericity tensors event by event.

    No caching is used: each observable calls these methods directly.
    """

    @staticmethod
    def _event_momenta(selector, root_file):
        px_all, py_all, pz_all = selector.load_momentum(root_file)
        for px_evt, py_evt, pz_evt in zip(px_all, py_all, pz_all):
            px = ak.to_numpy(px_evt)
            py = ak.to_numpy(py_evt)
            pz = ak.to_numpy(pz_evt)
            yield np.column_stack((px, py, pz))

    @staticmethod
    def _filter_nonzero(momenta):
        p = np.asarray(momenta, dtype=float)
        if p.ndim != 2 or p.shape[1] != 3:
            raise ValueError("momenta must have shape (N, 3)")
        norms = np.linalg.norm(p, axis=1)
        mask = norms > 0.0
        return p[mask], norms[mask]

    def tensor_xyz(self, momenta):
        p, norms = self._filter_nonzero(momenta)
        if len(p) == 0:
            return None

        denominator = np.sum(norms)
        weighted_outer = np.zeros((3, 3), dtype=float)
        for vec, mag in zip(p, norms):
            weighted_outer += np.outer(vec, vec) / mag
        return weighted_outer / denominator

    def tensor_xy(self, momenta):
        p, _ = self._filter_nonzero(momenta)
        pxy = p[:, :2]
        pt = np.linalg.norm(pxy, axis=1)
        mask = pt > 0.0
        pxy = pxy[mask]
        pt = pt[mask]
        if len(pxy) == 0:
            return None

        denominator = np.sum(pt)
        weighted_outer = np.zeros((2, 2), dtype=float)
        for vec, mag in zip(pxy, pt):
            weighted_outer += np.outer(vec, vec) / mag
        return weighted_outer / denominator

    def eigenvalues_xyz(self, momenta):
        tensor = self.tensor_xyz(momenta)
        if tensor is None:
            return None
        eigvals = np.linalg.eigvalsh(tensor)
        return np.sort(eigvals)[::-1]

    def eigenvalues_xy(self, momenta):
        tensor = self.tensor_xy(momenta)
        if tensor is None:
            return None
        eigvals = np.linalg.eigvalsh(tensor)
        return np.sort(eigvals)[::-1]
