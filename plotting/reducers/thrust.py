import numpy as np

from plotting.observables.thrust import compute_thrust_and_axis
from plotting.readers import KINEMATIC_READERS
from plotting.reducers.event_momenta import iter_event_momenta
from plotting.reducers.selections import kinematic_mask, visible_energy_mask


ONE_MINUS_THRUST_BINS = np.linspace(0.0, 0.5, 51)


def reduce_thrust(
    input_path,
    theta_cut=None,
    energy_cut=None,
    max_track_pt=None,
    max_track_energy=None,
    min_visible_energy=None,
    step_size="100 MB",
):
    result = {
        "one_minus_thrust": {
            "bins": ONE_MINUS_THRUST_BINS,
            "counts": {},
        }
    }

    for label, reader in KINEMATIC_READERS.items():
        counts = np.zeros(
            len(ONE_MINUS_THRUST_BINS) - 1,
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
            event_mask = visible_energy_mask(
                chunk,
                mask,
                min_visible_energy=min_visible_energy,
            )
            values = []

            for momenta in iter_event_momenta(chunk, mask, event_mask):
                thrust, _ = compute_thrust_and_axis(momenta)
                if np.isfinite(thrust):
                    values.append(1.0 - thrust)

            chunk_counts, _ = np.histogram(
                values,
                bins=ONE_MINUS_THRUST_BINS,
            )
            counts += chunk_counts.astype(np.int64)

        result["one_minus_thrust"]["counts"][label] = counts

    return result
