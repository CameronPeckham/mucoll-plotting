import awkward as ak
import numpy as np


def kinematic_mask(
    chunk,
    theta_cut=None,
    energy_cut=None,
    max_track_pt=None,
    max_track_energy=None,
):
    mask = ak.ones_like(chunk["energy"], dtype=bool)

    if theta_cut is not None:
        mask = (
            mask
            & (chunk["theta"] >= theta_cut)
            & (chunk["theta"] <= 180.0 - theta_cut)
        )

    if energy_cut is not None:
        mask = mask & (chunk["energy"] >= energy_cut)

    if max_track_pt is not None and "omega" in chunk:
        mask = mask & (chunk["pt"] <= max_track_pt)

    if max_track_energy is not None and "omega" in chunk:
        mask = mask & (chunk["energy"] <= max_track_energy)

    mask = (
        mask
        & np.isfinite(chunk["theta"])
        & np.isfinite(chunk["phi"])
        & np.isfinite(chunk["energy"])
        & np.isfinite(chunk["pt"])
    )

    return mask


def visible_energy_mask(chunk, object_mask, min_visible_energy=None):
    """Select events by their energy sum after object-level cuts."""
    if min_visible_energy is None:
        return ak.ones_like(
            ak.sum(chunk["energy"][object_mask], axis=1),
            dtype=bool,
        )

    visible_energy = ak.sum(chunk["energy"][object_mask], axis=1)
    return visible_energy > min_visible_energy
