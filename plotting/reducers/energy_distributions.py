import awkward as ak
import numpy as np

from plotting.readers import KINEMATIC_READERS
from plotting.reducers.histograms import (
    histogram_events,
    histogram_objects,
)
from plotting.reducers.selections import kinematic_mask


ENERGY_BINS = np.linspace(0.0, 11000.0, 51)


def reduce_energy_distributions(
    input_path,
    theta_cut=None,
    energy_cut=None,
    max_track_pt=None,
    max_track_energy=None,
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

    for label, reader in KINEMATIC_READERS.items():
        counts = {
            name: np.zeros(len(ENERGY_BINS) - 1, dtype=np.int64)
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

            counts["object_energy"] += histogram_objects(
                energy,
                ENERGY_BINS,
            )
            counts["object_pt"] += histogram_objects(
                pt,
                ENERGY_BINS,
            )
            counts["visible_energy"] += histogram_events(
                ak.sum(energy, axis=1),
                ENERGY_BINS,
            )
            counts["ht"] += histogram_events(
                ak.sum(pt, axis=1),
                ENERGY_BINS,
            )

        for name in names:
            result[name]["counts"][label] = counts[name]

    return result
