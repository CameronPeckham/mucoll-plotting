"""Resolve EDM4hep track states and convert helix parameters to kinematics."""

import awkward as ak
import numpy as np


MAGNETIC_FIELD = 5.0  # T
# The factor 0.3 converts qBR to GeV, while /1000 converts curvature in 1/mm.
PT_CONVERSION = 0.3 * MAGNETIC_FIELD / 1000  # GeV / (1/mm)

TRACK_STATE_LOCATIONS = {
    "interaction_point": 1,
    "first_hit": 2,
}


def selected_state_indices(raw_tracks, state_location):
    """Return the flattened state index requested for every final SiTrack."""
    if state_location not in TRACK_STATE_LOCATIONS:
        choices = ", ".join(TRACK_STATE_LOCATIONS)
        raise ValueError(f"Unknown track state location {state_location!r}; choose {choices}")

    # New readers provide the EDM4hep state location and per-track end offset.
    # Resolve by location so the code does not depend on a particular state order.
    if "locations" in raw_tracks and "track_states_end" in raw_tracks:
        requested_location = TRACK_STATE_LOCATIONS[state_location]
        event_indices = []
        for begins, ends, locations, si_indices in zip(
            ak.to_list(raw_tracks["track_states_begin"]),
            ak.to_list(raw_tracks["track_states_end"]),
            ak.to_list(raw_tracks["locations"]),
            ak.to_list(raw_tracks["si_tracks_index"]),
        ):
            selected = []
            for track_index in si_indices:
                if track_index < 0 or track_index >= len(begins):
                    raise IndexError(f"SiTracks index {track_index} is outside AllTracks")
                start = int(begins[track_index])
                stop = int(ends[track_index])
                if start < 0 or stop < start or stop > len(locations):
                    raise IndexError(
                        f"AllTracks index {track_index} has invalid state bounds "
                        f"{start}:{stop}"
                    )
                matches = [
                    index
                    for index in range(start, stop)
                    if int(locations[index]) == requested_location
                ]
                if len(matches) != 1:
                    raise ValueError(
                        f"AllTracks index {track_index} has {len(matches)} states "
                        f"at {state_location}"
                    )
                selected.append(matches[0])
            event_indices.append(selected)
        return ak.Array(event_indices)

    # Retain compatibility with older raw dictionaries. In the production
    # schema these two states are stored first and second, respectively.
    offset = 0 if state_location == "interaction_point" else 1
    si_track_index = raw_tracks["si_tracks_index"]
    return raw_tracks["track_states_begin"][si_track_index] + offset


def interpret_tracks(raw_tracks, state_location):
    """Select one track state per SiTrack and derive quality and momentum fields."""
    si_track_index = raw_tracks["si_tracks_index"]
    selected_track_states = selected_state_indices(raw_tracks, state_location)

    # Track-state quantities live in a flattened collection addressed by the
    # per-track begin index and the requested state offset.
    phi_rad = raw_tracks["phi"][selected_track_states]
    tan_lambda = raw_tracks["tan_lambda"][selected_track_states]
    omega = raw_tracks["omega"][selected_track_states]
    d0 = raw_tracks["d0"][selected_track_states]
    z0 = raw_tracks["z0"][selected_track_states]

    # Track-level fields instead use the SiTracks-to-AllTracks object index.
    chi2 = raw_tracks["chi2"][si_track_index]
    ndf = raw_tracks["ndf"][si_track_index]
    nholes = raw_tracks["nholes"][si_track_index]
    nhits = (raw_tracks["tracker_hits_end"] - raw_tracks["tracker_hits_begin"])[si_track_index]
    reduced_chi2 = ak.where(ndf > 0, chi2 / ndf, np.nan)

    # Curvature sign encodes charge; transverse momentum uses its magnitude.
    abs_omega = np.abs(omega)
    
    phi_deg = np.degrees(phi_rad)
    theta_deg = np.degrees(np.arctan2(ak.ones_like(tan_lambda), tan_lambda))
    
    pt_gev = ak.where(abs_omega > 0, PT_CONVERSION / abs_omega, np.inf)

    # Use a massless approximation.
    px_gev = pt_gev * np.cos(phi_rad)
    py_gev = pt_gev * np.sin(phi_rad)
    pz_gev = pt_gev * tan_lambda
    energy_gev = pt_gev * np.sqrt(1.0 + tan_lambda**2)

    return {
        "phi_deg": phi_deg,
        "theta_deg": theta_deg,

        "omega": omega,
        "tan_lambda": tan_lambda,
        "d0": d0,
        "z0": z0,

        "chi2": chi2,
        "ndf": ndf,
        "nholes": nholes,
        "nhits": nhits,
        "reduced_chi2": reduced_chi2,

        "pt_gev": pt_gev,
        "px_gev": px_gev,
        "py_gev": py_gev,
        "pz_gev": pz_gev,
        "energy_gev": energy_gev
    }
