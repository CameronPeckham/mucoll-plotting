import awkward as ak
import numpy as np

from plotting.readers import KINEMATIC_READERS
from plotting.reducers.histograms import (
    histogram_events,
    histogram_objects,
)
from plotting.reducers.selections import kinematic_mask, visible_energy_mask


ENERGY_BINS = np.linspace(0.0, 11000.0, 51)
LOW_VISIBLE_ENERGY_MAX = 2000.0


def _low_visible_energy_bins(zero_suppress):
    if zero_suppress:
        return np.geomspace(1.0, LOW_VISIBLE_ENERGY_MAX, 51)

    return np.concatenate(
        ([0.0], np.geomspace(1.0, LOW_VISIBLE_ENERGY_MAX, 50))
    )


def reduce_energy_distributions(
    input_path,
    theta_cut=None,
    energy_cut=None,
    max_track_pt=None,
    max_track_energy=None,
    min_visible_energy=None,
    zero_suppress_visible_energy=False,
    step_size="100 MB",
):
    names = [
        "object_energy",
        "object_pt",
        "visible_energy",
        "ht",
    ]

    result = {
        name: {
            "bins": ENERGY_BINS,
            "counts": {},
        }
        for name in names
    }
    low_visible_energy_bins = _low_visible_energy_bins(
        zero_suppress_visible_energy
    )
    result["visible_energy"]["suppressed"] = {}
    result["visible_energy"]["low_bins"] = low_visible_energy_bins
    result["visible_energy"]["low_counts"] = {}

    for label, reader in KINEMATIC_READERS.items():
        counts = {
            name: np.zeros(len(ENERGY_BINS) - 1, dtype=np.int64)
            for name in names
        }
        suppressed_visible_energy = 0
        low_visible_energy_counts = np.zeros(
            len(low_visible_energy_bins) - 1,
            dtype=np.int64,
        )

        for chunk in reader(input_path, step_size=step_size):
            mask = kinematic_mask(
                chunk,
                theta_cut=theta_cut,
                energy_cut=energy_cut,
                max_track_pt=max_track_pt,
                max_track_energy=max_track_energy,
            )

            energy = chunk["energy"][mask]
            pt = chunk["pt"][mask]
            visible_energy = ak.sum(energy, axis=1)

            if zero_suppress_visible_energy:
                suppressed_visible_energy += int(ak.sum(visible_energy == 0))

            event_mask = visible_energy_mask(
                chunk,
                mask,
                min_visible_energy=min_visible_energy,
            )
            energy = energy[event_mask]
            pt = pt[event_mask]
            visible_energy = visible_energy[event_mask]

            counts["object_energy"] += histogram_objects(
                energy,
                ENERGY_BINS,
            )
            counts["object_pt"] += histogram_objects(
                pt,
                ENERGY_BINS,
            )
            if zero_suppress_visible_energy:
                zero_energy = visible_energy == 0
                visible_energy = visible_energy[~zero_energy]

            counts["visible_energy"] += histogram_events(
                visible_energy,
                ENERGY_BINS,
            )
            low_visible_energy_counts += histogram_events(
                visible_energy,
                low_visible_energy_bins,
            )
            counts["ht"] += histogram_events(
                ak.sum(pt, axis=1),
                ENERGY_BINS,
            )

        for name in names:
            result[name]["counts"][label] = counts[name]
        result["visible_energy"]["suppressed"][label] = suppressed_visible_energy
        result["visible_energy"]["low_counts"][label] = (
            low_visible_energy_counts
        )

    return result
