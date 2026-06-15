import numpy as np

from plotting.readers import KINEMATIC_READERS
from plotting.reducers.histograms import histogram_objects
from plotting.reducers.selections import kinematic_mask, visible_energy_mask


THETA_BINS = np.linspace(0.0, 180.0, 51)
PHI_BINS = np.linspace(-180.0, 180.0, 51)


def reduce_angle_distributions(
    input_path,
    theta_cut=None,
    energy_cut=None,
    max_track_pt=None,
    max_track_energy=None,
    min_visible_energy=None,
    step_size="100 MB",
):
    result = {
        "theta": {
            "bins": THETA_BINS,
            "counts": {},
        },
        "phi": {
            "bins": PHI_BINS,
            "counts": {},
        },
    }

    for label, reader in KINEMATIC_READERS.items():
        theta_counts = np.zeros(len(THETA_BINS) - 1, dtype=np.int64)
        phi_counts = np.zeros(len(PHI_BINS) - 1, dtype=np.int64)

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

            theta_counts += histogram_objects(
                chunk["theta"][mask][event_mask],
                THETA_BINS,
            )
            phi_counts += histogram_objects(
                chunk["phi"][mask][event_mask],
                PHI_BINS,
            )

        result["theta"]["counts"][label] = theta_counts
        result["phi"]["counts"][label] = phi_counts

    return result
