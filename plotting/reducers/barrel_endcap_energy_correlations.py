import awkward as ak
import numpy as np

from plotting.readers import KINEMATIC_READERS
from plotting.reducers.energy_distributions import ENERGY_BINS
from plotting.reducers.selections import kinematic_mask


ENERGY_CORRELATION_BINS = np.geomspace(1.0, ENERGY_BINS[-1], 51)
CACHE_VERSION = 2


def _event_mask(barrel_energy, barrel_endcap_energy, min_visible_energy):
    mask = np.isfinite(barrel_energy) & np.isfinite(barrel_endcap_energy)
    if min_visible_energy is not None:
        mask = (
            mask
            & (barrel_energy > min_visible_energy)
            & (barrel_endcap_energy > min_visible_energy)
        )
    return mask


def reduce_barrel_endcap_energy_correlations(
    input_path,
    theta_cut=None,
    energy_cut=None,
    max_track_pt=None,
    max_track_energy=None,
    min_visible_energy=None,
    barrel_theta_cut=40.0,
    barrel_endcap_theta_cut=20.0,
    step_size="100 MB",
):
    result = {
        label: {
            "counts": np.zeros(
                (
                    len(ENERGY_CORRELATION_BINS) - 1,
                    len(ENERGY_CORRELATION_BINS) - 1,
                ),
                dtype=np.int64,
            ),
            "xbins": ENERGY_CORRELATION_BINS,
            "ybins": ENERGY_CORRELATION_BINS,
        }
        for label in KINEMATIC_READERS
    }

    for label, reader in KINEMATIC_READERS.items():
        for chunk in reader(input_path, step_size=step_size):
            barrel_mask = kinematic_mask(
                chunk,
                theta_cut=barrel_theta_cut,
                energy_cut=energy_cut,
                max_track_pt=max_track_pt,
                max_track_energy=max_track_energy,
            )
            barrel_endcap_mask = kinematic_mask(
                chunk,
                theta_cut=barrel_endcap_theta_cut,
                energy_cut=energy_cut,
                max_track_pt=max_track_pt,
                max_track_energy=max_track_energy,
            )
            barrel_energy = ak.to_numpy(
                ak.sum(chunk["energy"][barrel_mask], axis=1)
            )
            barrel_endcap_energy = ak.to_numpy(
                ak.sum(chunk["energy"][barrel_endcap_mask], axis=1)
            )
            event_mask = _event_mask(
                barrel_energy,
                barrel_endcap_energy,
                min_visible_energy,
            )
            counts, _, _ = np.histogram2d(
                barrel_endcap_energy[event_mask],
                barrel_energy[event_mask],
                bins=(ENERGY_CORRELATION_BINS, ENERGY_CORRELATION_BINS),
            )
            result[label]["counts"] += counts.astype(np.int64)

    return result
