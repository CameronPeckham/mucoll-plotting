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


def _filter_nonzero(momenta):
    """Remove zero-momentum particles."""
    p = np.asarray(momenta, dtype=float)
    if p.ndim != 2 or p.shape[1] != 3:
        raise ValueError("momenta must have shape (N, 3)")

    norms = np.linalg.norm(p, axis=1)
    mask = norms > 0.0
    return p[mask], norms[mask]


def compute_linearized_sphericity_tensor_xyz(momenta):
    """Compute the 3D linearized sphericity tensor for one event."""
    p, norms = _filter_nonzero(momenta)
    if len(p) == 0:
        return None

    denominator = np.sum(norms)
    tensor = np.zeros((3, 3), dtype=float)

    for vec, mag in zip(p, norms):
        tensor += np.outer(vec, vec) / mag

    return tensor / denominator


def compute_sphericity_eigenvalues_xyz(momenta):
    """Compute the eigenvalues of the linearized sphericity tensor for one event."""
    tensor = compute_linearized_sphericity_tensor_xyz(momenta)
    if tensor is None:
        return None

    eigvals = np.linalg.eigvalsh(tensor)
    return np.sort(eigvals)[::-1]


def compute_sphericity(events):
    """Return a 1D NumPy array of event-by-event sphericity values."""
    values = []

    for momenta in _event_momenta(events):
        eig = compute_sphericity_eigenvalues_xyz(momenta)
        if eig is None:
            continue
        values.append(1.5 * (eig[1] + eig[2]))

    return np.asarray(values)


def compute_aplanarity(events):
    """Return a 1D NumPy array of event-by-event aplanarity values."""
    values = []

    for momenta in _event_momenta(events):
        eig = compute_sphericity_eigenvalues_xyz(momenta)
        if eig is None:
            continue
        values.append(1.5 * eig[2])

    return np.asarray(values)


def compute_c_parameter(events):
    """Return a 1D NumPy array of event-by-event C-parameter values."""
    values = []

    for momenta in _event_momenta(events):
        eig = compute_sphericity_eigenvalues_xyz(momenta)
        if eig is None:
            continue

        l1, l2, l3 = eig
        values.append(3.0 * (l1 * l2 + l1 * l3 + l2 * l3))

    return np.asarray(values)


def compute_d_parameter(events):
    """Return a 1D NumPy array of event-by-event D-parameter values."""
    values = []

    for momenta in _event_momenta(events):
        eig = compute_sphericity_eigenvalues_xyz(momenta)
        if eig is None:
            continue

        l1, l2, l3 = eig
        values.append(27.0 * l1 * l2 * l3)

    return np.asarray(values)