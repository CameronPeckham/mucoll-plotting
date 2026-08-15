"""Attach event-level shape observables to an interpreted collection."""

import awkward as ak
import numpy as np

from plotting.observables.sphericity import compute_tensor_event_shapes
from plotting.observables.thrust import compute_thrust_and_axis


EVENT_SHAPE_FIELDS = [
    "one_minus_thrust",
    "sphericity",
    "aplanarity",
    "c_parameter",
    "d_parameter",
]


def _event_momenta(px, py, pz):
    """Convert three component arrays to an (N, 3) momentum matrix."""
    return np.column_stack((px, py, pz))


def add_event_shapes(collection):
    """Return a shallow copy with thrust and tensor-shape fields added."""
    updated = dict(collection)
    values = {field: [] for field in EVENT_SHAPE_FIELDS}

    # Shape algorithms operate on one dense momentum matrix at a time, so the
    # jagged Awkward arrays are traversed event by event.
    for px, py, pz in zip(
        ak.to_list(collection["px_gev"]),
        ak.to_list(collection["py_gev"]),
        ak.to_list(collection["pz_gev"]),
    ):
        momenta = _event_momenta(px, py, pz)

        thrust, _ = compute_thrust_and_axis(momenta)
        tensor_shapes = compute_tensor_event_shapes(momenta)

        # Empty and single-object events have undefined event shapes.
        values["one_minus_thrust"].append(1.0 - thrust if np.isfinite(thrust) else np.nan)

        for field in EVENT_SHAPE_FIELDS[1:]:
            value = np.nan if tensor_shapes is None else tensor_shapes[field]
            values[field].append(value)

    for field, field_values in values.items():
        updated[field] = np.asarray(field_values, dtype=float)

    return updated
