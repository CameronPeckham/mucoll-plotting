import numpy as np

from plotting.observables.sphericity import compute_tensor_event_shapes
from plotting.readers import KINEMATIC_READERS
from plotting.reducers.event_momenta import iter_event_momenta
from plotting.reducers.selections import kinematic_mask, visible_energy_mask


SHAPE_BINS = {
    "sphericity": np.linspace(0.0, 1.0, 51),
    "aplanarity": np.linspace(0.0, 0.5, 51),
    "c_parameter": np.linspace(0.0, 1.0, 51),
    "d_parameter": np.linspace(0.0, 1.0, 51),
}


def reduce_tensor_event_shapes(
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
            "counts": {},
        }
        for name, bins in SHAPE_BINS.items()
    }

    for label, reader in KINEMATIC_READERS.items():
        counts = {
            name: np.zeros(len(bins) - 1, dtype=np.int64)
            for name, bins in SHAPE_BINS.items()
        }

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
            values = {name: [] for name in SHAPE_BINS}

            for momenta in iter_event_momenta(chunk, mask, event_mask):
                shapes = compute_tensor_event_shapes(momenta)
                if shapes is None:
                    continue

                for name, value in shapes.items():
                    if np.isfinite(value):
                        values[name].append(value)

            for name, bins in SHAPE_BINS.items():
                chunk_counts, _ = np.histogram(values[name], bins=bins)
                counts[name] += chunk_counts.astype(np.int64)

        for name in SHAPE_BINS:
            result[name]["counts"][label] = counts[name]

    return result
