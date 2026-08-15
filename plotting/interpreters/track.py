"""Resolve EDM4hep track states and convert helix parameters to kinematics."""

import awkward as ak
import numpy as np


MAGNETIC_FIELD = 5.0  # T
# The factor 0.3 converts qBR to GeV, while /1000 converts curvature in 1/mm.
PT_CONVERSION = 0.3 * MAGNETIC_FIELD / 1000  # GeV / (1/mm)


def interpret_tracks(raw_tracks, state_location):
    """Select one track state per SiTrack and derive quality and momentum fields."""

    # EDM4hep stores the interaction-point and first-hit states consecutively.
    if state_location == "interaction_point":
        offset = 0
    elif state_location == "first_hit":
        offset = 1
        
    si_track_index = raw_tracks["si_tracks_index"]
    track_states_begin = raw_tracks["track_states_begin"]
    
    selected_track_states = track_states_begin[si_track_index] + offset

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
    reduced_chi2 = chi2 / ndf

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
