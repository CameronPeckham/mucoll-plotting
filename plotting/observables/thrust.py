import awkward as ak
import numpy as np


def _event_momenta(events):
    """Yield one (N, 3) NumPy array of momenta per event."""
    px_all = events["px"]
    py_all = events["py"]
    pz_all = events["pz"]

    for px_evt, py_evt, pz_evt in zip(px_all, py_all, pz_all):
        px = ak.to_numpy(px_evt)
        py = ak.to_numpy(py_evt)
        pz = ak.to_numpy(pz_evt)
        yield np.column_stack((px, py, pz))


def _unit_vector(vec):
    """Return vec / |vec| for a nonzero vector."""
    norm = np.linalg.norm(vec)
    if norm == 0.0:
        raise ValueError("cannot normalize a zero vector")
    return vec / norm


def _iterative_thrust_fallback(momenta, max_iterations=100, tolerance=1e-12):
    """Fallback numerical thrust maximization for a single event."""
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
    """Compute thrust T and thrust axis n for one event."""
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


def compute_one_minus_thrust(events):
    """Return a 1D NumPy array of event-by-event values of 1 - T."""
    values = []

    for momenta in _event_momenta(events):
        thrust, _ = compute_thrust_and_axis(momenta)
        if np.isfinite(thrust):
            values.append(1.0 - thrust)

    return np.asarray(values)