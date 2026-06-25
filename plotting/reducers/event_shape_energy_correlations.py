import awkward as ak
import numpy as np

from plotting.observables.sphericity import compute_tensor_event_shapes
from plotting.observables.thrust import compute_thrust_and_axis
from plotting.readers import KINEMATIC_READERS
from plotting.reducers.event_momenta import iter_event_momenta
from plotting.reducers.selections import kinematic_mask, visible_energy_mask
from plotting.reducers.tensor_event_shapes import SHAPE_BINS
from plotting.reducers.thrust import ONE_MINUS_THRUST_BINS


VISIBLE_ENERGY_BINS = np.linspace(0.0, 11000.0, 51)
LOW_VISIBLE_ENERGY_BINS = np.linspace(0.0, 2000.0, 51)
CACHE_VERSION = 4
LOW_EVENT_SHAPE_MIN = 1.0e-6
ZERO_BIN_UPPER_EDGE = np.nextafter(0.0, 1.0)
EVENT_SHAPE_BINS = {
    "one_minus_thrust": ONE_MINUS_THRUST_BINS,
    **SHAPE_BINS,
}
LOW_ENERGY_EVENT_SHAPE_BINS = {
    name: np.concatenate(
        (
            [0.0, ZERO_BIN_UPPER_EDGE],
            np.geomspace(LOW_EVENT_SHAPE_MIN, bins[-1], 50),
        )
    )
    for name, bins in EVENT_SHAPE_BINS.items()
}


def reduce_event_shape_analysis(
    input_path,
    theta_cut=None,
    energy_cut=None,
    max_track_pt=None,
    max_track_energy=None,
    min_visible_energy=None,
    step_size="100 MB",
):
    result = {
        name: {
            "bins": bins,
            "counts": {
                label: np.zeros(len(bins) - 1, dtype=np.int64)
                for label in KINEMATIC_READERS
            },
            "energy_bins": VISIBLE_ENERGY_BINS,
            "energy_counts": {
                label: np.zeros(
                    (len(bins) - 1, len(VISIBLE_ENERGY_BINS) - 1),
                    dtype=np.int64,
                )
                for label in KINEMATIC_READERS
            },
            "low_energy_bins": LOW_VISIBLE_ENERGY_BINS,
            "low_energy_shape_bins": LOW_ENERGY_EVENT_SHAPE_BINS[name],
            "low_energy_counts": {
                label: np.zeros(
                    (
                        len(LOW_ENERGY_EVENT_SHAPE_BINS[name]) - 1,
                        len(LOW_VISIBLE_ENERGY_BINS) - 1,
                    ),
                    dtype=np.int64,
                )
                for label in KINEMATIC_READERS
            },
        }
        for name, bins in EVENT_SHAPE_BINS.items()
    }

    for label, reader in KINEMATIC_READERS.items():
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
            visible_energy = ak.to_numpy(
                ak.sum(chunk["energy"][mask], axis=1)[event_mask]
            )
            values = {name: [] for name in EVENT_SHAPE_BINS}
            energies = {name: [] for name in EVENT_SHAPE_BINS}

            for event_energy, momenta in zip(
                visible_energy,
                iter_event_momenta(chunk, mask, event_mask),
            ):
                tensor_shapes = compute_tensor_event_shapes(momenta)
                if tensor_shapes is not None:
                    for name, value in tensor_shapes.items():
                        if np.isfinite(value) and np.isfinite(event_energy):
                            values[name].append(value)
                            energies[name].append(event_energy)

                thrust, _ = compute_thrust_and_axis(momenta)
                if np.isfinite(thrust) and np.isfinite(event_energy):
                    values["one_minus_thrust"].append(1.0 - thrust)
                    energies["one_minus_thrust"].append(event_energy)

            for name, bins in EVENT_SHAPE_BINS.items():
                shape_counts, _ = np.histogram(values[name], bins=bins)
                counts, _, _ = np.histogram2d(
                    values[name],
                    energies[name],
                    bins=(bins, VISIBLE_ENERGY_BINS),
                )
                low_energy_counts, _, _ = np.histogram2d(
                    values[name],
                    energies[name],
                    bins=(
                        LOW_ENERGY_EVENT_SHAPE_BINS[name],
                        LOW_VISIBLE_ENERGY_BINS,
                    ),
                )
                result[name]["counts"][label] += shape_counts.astype(np.int64)
                result[name]["energy_counts"][label] += counts.astype(np.int64)
                result[name]["low_energy_counts"][label] += (
                    low_energy_counts.astype(np.int64)
                )

    return result
