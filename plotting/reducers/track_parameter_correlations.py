import awkward as ak
import numpy as np

from plotting.readers.track import iter_track_kinematics
from plotting.reducers.selections import kinematic_mask, visible_energy_mask


OMEGA_BINS = np.logspace(-7, np.log10(0.005), 51)
MOMENTUM_BINS = np.linspace(0.0, 11000.0, 51)


def _flatten(values):
    return ak.to_numpy(ak.flatten(values))


def reduce_track_parameter_correlations(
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
            "xbins": OMEGA_BINS,
            "ybins": MOMENTUM_BINS,
            "counts": np.zeros(
                (len(OMEGA_BINS) - 1, len(MOMENTUM_BINS) - 1),
                dtype=np.int64,
            ),
        }
        for name in ("omega_energy", "omega_pt")
    }

    for chunk in iter_track_kinematics(input_path, step_size=step_size):
        selection = kinematic_mask(
            chunk,
            theta_cut=theta_cut,
            energy_cut=energy_cut,
            max_track_pt=max_track_pt,
            max_track_energy=max_track_energy,
        )
        event_mask = visible_energy_mask(
            chunk,
            selection,
            min_visible_energy=min_visible_energy,
        )
        omega = np.abs(
            _flatten(chunk["omega"][selection][event_mask])
        )

        for name, field in (
            ("omega_energy", "energy"),
            ("omega_pt", "pt"),
        ):
            values = _flatten(chunk[field][selection][event_mask])
            finite = np.isfinite(omega) & np.isfinite(values)
            counts, _, _ = np.histogram2d(
                omega[finite],
                values[finite],
                bins=(OMEGA_BINS, MOMENTUM_BINS),
            )
            result[name]["counts"] += counts.astype(np.int64)

    return result
