"""Compute one physics quantity from arrays returned by a selector.
"""

import awkward as ak
import numpy as np


def _unit_vector(vec):
    # Normalize a nonzero candidate axis before projecting momenta onto it.
    norm = np.linalg.norm(vec)
    if norm == 0.0:
        raise ValueError("cannot normalize a zero vector")
    return vec / norm


def _iterative_thrust_fallback(momenta, max_iterations=100, tolerance=1e-12):
    # Use a simple sign-iteration method only when the main deterministic search is degenerate.
    p = np.asarray(momenta, dtype=float)
    denominator = np.sum(np.linalg.norm(p, axis=1))
    if denominator == 0.0:
        return np.nan

    magnitudes = np.linalg.norm(p, axis=1)
    order = np.argsort(magnitudes)[::-1]
    seeds = [_unit_vector(p[i]) for i in order[: min(len(p), 25)] if magnitudes[i] > 0.0]

    total_p = np.sum(p, axis=0)
    if np.linalg.norm(total_p) > 0.0:
        seeds.append(_unit_vector(total_p))

    best_thrust = 0.0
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
        best_thrust = max(best_thrust, thrust)
    return best_thrust


def compute_thrust(momenta):
    # Compute the event thrust T from an array of 3-momenta with shape (N, 3).
    p = np.asarray(momenta, dtype=float)
    if p.ndim != 2 or p.shape[1] != 3:
        raise ValueError("momenta must have shape (N, 3)")

    magnitudes = np.linalg.norm(p, axis=1)
        # Remove zero-momentum entries so they do not affect candidate-axis construction.
    mask = magnitudes > 0.0
    p = p[mask]
    magnitudes = magnitudes[mask]

    n_particles = len(p)
    if n_particles < 2:
        return np.nan

    momentum_sum = np.sum(magnitudes)
    if momentum_sum == 0.0:
        return np.nan
        # A two-particle event is perfectly pencil-like, so T = 1 exactly.
    if n_particles == 2:
        return 1.0
    # Rivet uses a special three-particle shortcut, which we keep here for consistency.
    if n_particles == 3:
        order = np.argsort(np.sum(p * p, axis=1))[::-1]
        p_sorted = p[order]
        return 2.0 * np.linalg.norm(p_sorted[0]) / momentum_sum

    best_val = 0.0
    best_axis = None
        # In the general case, scan over pairs of particles to build candidate thrust axes.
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
    return np.sum(np.abs(p @ axis)) / momentum_sum


class OneMinusThrustObservable:
    name = "one_minus_thrust"
    xlabel = r"$1 - T$"

    def compute_from_events(self, px_all, py_all, pz_all, status_all=None, require_status_one=False):
        values = []
        if status_all is None:
            iterator = zip(px_all, py_all, pz_all)
            for px_evt, py_evt, pz_evt in iterator:
                px = ak.to_numpy(px_evt)
                py = ak.to_numpy(py_evt)
                pz = ak.to_numpy(pz_evt)
                momenta = np.column_stack((px, py, pz))
                thrust = compute_thrust(momenta)
                if np.isfinite(thrust):
                    values.append(1.0 - thrust)
        else:
            iterator = zip(px_all, py_all, pz_all, status_all)
            for px_evt, py_evt, pz_evt, status_evt in iterator:
                mask = (status_evt == 1) if require_status_one else np.ones(len(px_evt), dtype=bool)
                px = ak.to_numpy(px_evt[mask])
                py = ak.to_numpy(py_evt[mask])
                pz = ak.to_numpy(pz_evt[mask])
                momenta = np.column_stack((px, py, pz))
                thrust = compute_thrust(momenta)
                if np.isfinite(thrust):
                    values.append(1.0 - thrust)
        return np.asarray(values)
