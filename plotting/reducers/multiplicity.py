import awkward as ak
import numpy as np
import uproot

from plotting.readers import KINEMATIC_READERS
from plotting.readers.base import resolve_root_files
from plotting.reducers.histograms import histogram_events
from plotting.reducers.selections import kinematic_mask, visible_energy_mask


MULTIPLICITY_BINS = np.linspace(0.0, 200.0, 51)
CACHE_VERSION = 2


def _count_events(root_files):
    total = 0

    for root_file in root_files:
        with uproot.open(root_file) as handle:
            total += handle["events"].num_entries

    return total


def reduce_multiplicity(
    input_path,
    theta_cut=None,
    energy_cut=None,
    max_track_pt=None,
    max_track_energy=None,
    min_visible_energy=None,
    step_size="100 MB",
):
    root_files = resolve_root_files(input_path)
    result = {
        "multiplicity": {
            "bins": MULTIPLICITY_BINS,
            "counts": {},
        },
        "summary": {
            "root_files": len(root_files),
            "events": _count_events(root_files),
            "object_counts": {},
        },
    }

    for label, reader in KINEMATIC_READERS.items():
        counts = np.zeros(len(MULTIPLICITY_BINS) - 1, dtype=np.int64)
        total_events = 0
        total_objects = 0
        nonempty_events = 0

        for chunk in reader(input_path, step_size=step_size):
            mask = kinematic_mask(
                chunk,
                theta_cut=theta_cut,
                energy_cut=energy_cut,
                max_track_pt=max_track_pt,
                max_track_energy=max_track_energy,
            )
            event_mask = visible_energy_mask(
                chunk,
                mask,
                min_visible_energy=min_visible_energy,
            )
            multiplicity = ak.num(
                chunk["energy"][mask][event_mask],
                axis=1,
            )
            counts += histogram_events(multiplicity, MULTIPLICITY_BINS)
            total_events += len(multiplicity)
            total_objects += int(ak.sum(multiplicity))
            nonempty_events += int(ak.sum(multiplicity > 0))

        result["multiplicity"]["counts"][label] = counts
        result["summary"]["object_counts"][label] = {
            "events": total_events,
            "objects": total_objects,
            "nonempty_events": nonempty_events,
            "average": (
                total_objects / total_events
                if total_events
                else 0.0
            ),
        }

    return result
