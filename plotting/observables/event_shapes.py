import awkward as ak
import numpy as np

from .sphericity_tensor import LinearizedSphericityTensor


def _unit_vector(vec):
    norm = np.linalg.norm(vec)
    if norm == 0.0:
        raise ValueError("cannot normalize a zero vector")
    return vec / norm


def _iterative_thrust_fallback(momenta, max_iterations=100, tolerance=1e-12):
    p = np.asarray(momenta, dtype=float)
    denominator = np.sum(np.linalg.norm(p, axis=1))
    if denominator == 0.0:
        return np.nan, None

    magnitudes = np.linalg.norm(p, axis=1)
    order = np.argsort(magnitudes)[::-1]
    seeds = [_unit_vector(p[i]) for i in order[: min(len(p), 25)] if magnitudes[i] > 0.0]

    total_p = np.sum(p, axis=0)
    if np.linalg.norm(total_p) > 0.0:
        seeds.append(_unit_vector(total_p))

    best_thrust = 0.0
    best_axis = None
    for axis in seeds:
        for _ in range(max_iterations):
            signs = np.sign(p @ axis)
            signs[signs == 0.0] = 1.0
            updated_axis = np.sum(signs[:, None] * p, axis=0)
            updated_norm = np.linalg.norm(updated_axis)
            if updated_norm == 0.0:
                break
            updated_axis /= updated_norm
            if np.dot(updated_axis, axis) < 0.0:
                updated_axis *= -1.0
            if np.linalg.norm(updated_axis - axis) < tolerance:
                axis = updated_axis
                break
            axis = updated_axis

        thrust = np.sum(np.abs(p @ axis)) / denominator
        if thrust > best_thrust:
            best_thrust = thrust
            best_axis = axis.copy()

    return best_thrust, best_axis


def compute_thrust_and_axis(momenta):
    p = np.asarray(momenta, dtype=float)
    if p.ndim != 2 or p.shape[1] != 3:
        raise ValueError("momenta must have shape (N, 3)")

    magnitudes = np.linalg.norm(p, axis=1)
    mask = magnitudes > 0.0
    p = p[mask]
    magnitudes = magnitudes[mask]

    n_particles = len(p)
    if n_particles < 2:
        return np.nan, None

    momentum_sum = np.sum(magnitudes)
    if momentum_sum == 0.0:
        return np.nan, None

    if n_particles == 2:
        axis = _unit_vector(p[0])
        return 1.0, axis

    if n_particles == 3:
        order = np.argsort(np.sum(p * p, axis=1))[::-1]
        p_sorted = p[order]
        axis = _unit_vector(p_sorted[0])
        thrust = 2.0 * np.linalg.norm(p_sorted[0]) / momentum_sum
        return thrust, axis

    best_val = 0.0
    best_axis = None
    for k in range(1, n_particles):
        for j in range(k):
            tv = np.cross(p[j], p[k])
            if np.linalg.norm(tv) == 0.0:
                continue

            ptot = np.zeros(3, dtype=float)
            for l in range(n_particles):
                if l == j or l == k:
                    continue
                if np.dot(p[l], tv) > 0.0:
                    ptot += p[l]
                else:
                    ptot -= p[l]

            candidates = [
                ptot - p[j] - p[k],
                ptot - p[j] + p[k],
                ptot + p[j] - p[k],
                ptot + p[j] + p[k],
            ]

            for candidate in candidates:
                tval = np.dot(candidate, candidate)
                if tval > best_val:
                    best_val = tval
                    best_axis = candidate

    if best_axis is None or best_val == 0.0:
        return _iterative_thrust_fallback(p)

    axis = _unit_vector(best_axis)
    thrust = np.sum(np.abs(p @ axis)) / momentum_sum
    return thrust, axis


class _MomentumEventObservable:
    def _event_momenta(self, selector, root_file):
        px_all, py_all, pz_all = selector.load_momentum(root_file)
        for px_evt, py_evt, pz_evt in zip(px_all, py_all, pz_all):
            px = ak.to_numpy(px_evt)
            py = ak.to_numpy(py_evt)
            pz = ak.to_numpy(pz_evt)
            yield np.column_stack((px, py, pz))


class OneMinusThrustObservable(_MomentumEventObservable):
    name = "thrust"
    xlabel = r"$1 - T$"

    def compute(self, selector, root_file):
        values = []
        for momenta in self._event_momenta(selector, root_file):
            thrust, _ = compute_thrust_and_axis(momenta)
            if np.isfinite(thrust):
                values.append(1.0 - thrust)
        return np.asarray(values)

    def default_bins(self):
        return np.linspace(0.0, 0.5, 51)


class TransverseThrustObservable(_MomentumEventObservable):
    name = "transverse_thrust"
    xlabel = r"$1 - T_{\perp}$"

    @staticmethod
    def _compute_tau_perp_and_axis(momenta):
        p = np.asarray(momenta, dtype=float)
        if p.ndim != 2 or p.shape[1] != 3:
            raise ValueError("momenta must have shape (N, 3)")
        pt_vectors = p[:, :2]
        pt = np.linalg.norm(pt_vectors, axis=1)
        mask = pt > 0.0
        pt_vectors = pt_vectors[mask]
        pt = pt[mask]
        if len(pt_vectors) < 2:
            return np.nan, None

        denom = np.sum(pt)
        if denom == 0.0:
            return np.nan, None

        best_val = -np.inf
        best_axis = None
        for vec in pt_vectors:
            axis = vec / np.linalg.norm(vec)
            t_val = np.sum(np.abs(pt_vectors @ axis)) / denom
            if t_val > best_val:
                best_val = t_val
                best_axis = axis

        return 1.0 - best_val, best_axis

    def compute(self, selector, root_file):
        values = []
        for momenta in self._event_momenta(selector, root_file):
            tau_perp, _ = self._compute_tau_perp_and_axis(momenta)
            if np.isfinite(tau_perp):
                values.append(tau_perp)
        return np.asarray(values)

    def default_bins(self):
        return np.linspace(0.0, 1.0 - 2.0 / np.pi, 51)


class ThrustMinorObservable(_MomentumEventObservable):
    name = "thrust_minor"
    xlabel = r"$T_{m}$"

    def compute(self, selector, root_file):
        values = []
        helper = TransverseThrustObservable()
        for momenta in self._event_momenta(selector, root_file):
            p = np.asarray(momenta, dtype=float)
            pt_vectors = p[:, :2]
            pt = np.linalg.norm(pt_vectors, axis=1)
            mask = pt > 0.0
            pt_vectors = pt_vectors[mask]
            pt = pt[mask]
            if len(pt_vectors) < 2:
                continue
            denom = np.sum(pt)
            _, axis = helper._compute_tau_perp_and_axis(momenta)
            if axis is None or denom == 0.0:
                continue
            cross_mag = np.abs(pt_vectors[:, 0] * axis[1] - pt_vectors[:, 1] * axis[0])
            values.append(np.sum(cross_mag) / denom)
        return np.asarray(values)

    def default_bins(self):
        return np.linspace(0.0, 2.0 / np.pi, 51)


class _SphericityObservable(_MomentumEventObservable):
    tensor = LinearizedSphericityTensor()


class SphericityObservable(_SphericityObservable):
    name = "sphericity"
    xlabel = r"$S$"

    def compute(self, selector, root_file):
        values = []
        for momenta in self._event_momenta(selector, root_file):
            eig = self.tensor.eigenvalues_xyz(momenta)
            if eig is None:
                continue
            values.append(1.5 * (eig[1] + eig[2]))
        return np.asarray(values)

    def default_bins(self):
        return np.linspace(0.0, 1.0, 51)


class AplanarityObservable(_SphericityObservable):
    name = "aplanarity"
    xlabel = r"$A$"

    def compute(self, selector, root_file):
        values = []
        for momenta in self._event_momenta(selector, root_file):
            eig = self.tensor.eigenvalues_xyz(momenta)
            if eig is None:
                continue
            values.append(1.5 * eig[2])
        return np.asarray(values)

    def default_bins(self):
        return np.linspace(0.0, 0.5, 51)


class TransverseSphericityObservable(_SphericityObservable):
    name = "transverse_sphericity"
    xlabel = r"$S_{\perp}$"

    def compute(self, selector, root_file):
        values = []
        for momenta in self._event_momenta(selector, root_file):
            eig = self.tensor.eigenvalues_xy(momenta)
            if eig is None:
                continue
            values.append(2.0 * eig[1] / (eig[0] + eig[1]))
        return np.asarray(values)

    def default_bins(self):
        return np.linspace(0.0, 1.0, 51)


class CParameterObservable(_SphericityObservable):
    name = "c_parameter"
    xlabel = r"$C$"

    def compute(self, selector, root_file):
        values = []
        for momenta in self._event_momenta(selector, root_file):
            eig = self.tensor.eigenvalues_xyz(momenta)
            if eig is None:
                continue
            l1, l2, l3 = eig
            values.append(3.0 * (l1 * l2 + l1 * l3 + l2 * l3))
        return np.asarray(values)

    def default_bins(self):
        return np.linspace(0.0, 1.0, 51)


class DParameterObservable(_SphericityObservable):
    name = "d_parameter"
    xlabel = r"$D$"

    def compute(self, selector, root_file):
        values = []
        for momenta in self._event_momenta(selector, root_file):
            eig = self.tensor.eigenvalues_xyz(momenta)
            if eig is None:
                continue
            l1, l2, l3 = eig
            values.append(27.0 * l1 * l2 * l3)
        return np.asarray(values)

    def default_bins(self):
        return np.linspace(0.0, 1.0, 51)
