import awkward as ak
import numpy as np


def iter_event_momenta(chunk, mask, event_mask=None):
    """Yield one (N, 3) momentum array per event after object selection."""
    missing = {"px", "py", "pz"} - chunk.keys()
    if missing:
        fields = ", ".join(sorted(missing))
        raise ValueError(f"Kinematic reader chunk is missing momentum fields: {fields}")

    px = chunk["px"][mask]
    py = chunk["py"][mask]
    pz = chunk["pz"][mask]

    if event_mask is not None:
        px = px[event_mask]
        py = py[event_mask]
        pz = pz[event_mask]

    for px_event, py_event, pz_event in zip(px, py, pz):
        yield np.column_stack(
            (
                ak.to_numpy(px_event),
                ak.to_numpy(py_event),
                ak.to_numpy(pz_event),
            )
        )
