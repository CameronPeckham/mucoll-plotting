"""Linearized sphericity-tensor observables for a single event."""

import numpy as np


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

    # Linearization weights each outer product by 1/|p|, making the normalized
    # tensor linear rather than quadratic in particle momentum.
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

    # The tensor is real and symmetric, so eigvalsh is both stable and real.
    eigvals = np.linalg.eigvalsh(tensor)
    return np.sort(eigvals)[::-1]


def compute_tensor_event_shapes(momenta):
    """Compute S, A, C, and D for one event."""
    eigenvalues = compute_sphericity_eigenvalues_xyz(momenta)
    if eigenvalues is None:
        return None

    l1, l2, l3 = eigenvalues
    return {
        "sphericity": 1.5 * (l2 + l3),
        "aplanarity": 1.5 * l3,
        "c_parameter": 3.0 * (l1 * l2 + l1 * l3 + l2 * l3),
        "d_parameter": 27.0 * l1 * l2 * l3,
    }
