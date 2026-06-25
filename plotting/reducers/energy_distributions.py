import awkward as ak
import numpy as np

from plotting.readers import KINEMATIC_READERS
from plotting.reducers.histograms import (
    histogram_events,
    histogram_objects,
)
from plotting.reducers.selections import kinematic_mask, visible_energy_mask


ENERGY_BINS = np.linspace(0.0, 11000.0, 51)


def _detail_energy_bins():
    return np.geomspace(1.0, ENERGY_BINS[-1], 51)


def reduce_energy_distributions(
    input_path,
    theta_cut=None,
    energy_cut=None,
    max_track_pt=None,
    max_track_energy=None,
    min_visible_energy=None,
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
    detail_energy_bins = _detail_energy_bins()
    for name in names:
        result[name]["detail_bins"] = detail_energy_bins
        result[name]["detail_counts"] = {}

    for label, reader in KINEMATIC_READERS.items():
        counts = {
            name: np.zeros(len(ENERGY_BINS) - 1, dtype=np.int64)
            for name in names
        }
        detail_counts = {
            name: np.zeros(len(detail_energy_bins) - 1, dtype=np.int64)
            for name in names
        }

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
            detail_counts["object_energy"] += histogram_objects(
                energy,
                detail_energy_bins,
            )
            counts["object_pt"] += histogram_objects(
                pt,
                ENERGY_BINS,
            )
            detail_counts["object_pt"] += histogram_objects(
                pt,
                detail_energy_bins,
            )
            counts["visible_energy"] += histogram_events(
                visible_energy,
                ENERGY_BINS,
            )
            detail_counts["visible_energy"] += histogram_events(
                visible_energy,
                detail_energy_bins,
            )
            ht = ak.sum(pt, axis=1)
            counts["ht"] += histogram_events(
                ht,
                ENERGY_BINS,
            )
            detail_counts["ht"] += histogram_events(
                ht,
                detail_energy_bins,
            )

        for name in names:
            result[name]["counts"][label] = counts[name]
            result[name]["detail_counts"][label] = detail_counts[name]

    return result
