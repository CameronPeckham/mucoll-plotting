"""Object- and event-level selections for reconstructed tracks."""

import awkward as ak


def apply_track_cuts(
        tracks, 
        min_theta,
        max_theta,
        min_obj_energy,
        min_event_energy,
        max_holes,
        max_reduced_chi2,
        min_hits        
):
    """Apply acceptance, energy, and track-quality selections."""
    # Object masks filter entries inside each event.
    theta_deg = tracks["theta_deg"]
    obj_energy_gev = tracks["energy_gev"]
    
    object_mask = (theta_deg >= min_theta) & (theta_deg <= max_theta)

    if min_obj_energy is not None:
        object_mask = object_mask & (obj_energy_gev >= min_obj_energy)

    if max_holes is not None:
        nholes = tracks["nholes"]
        object_mask = object_mask & (nholes <= max_holes)

    if max_reduced_chi2 is not None:
        reduced_chi2 = tracks["reduced_chi2"]
        object_mask = object_mask & (reduced_chi2 <= max_reduced_chi2)

    if min_hits is not None:
        nhits = tracks["nhits"]
        object_mask = object_mask & (nhits >= min_hits)

    filtered_tracks = {key: value[object_mask] for key, value in tracks.items()}
    
    # Event energy is evaluated only from tracks that survived the cuts above.
    if min_event_energy is None:
        return filtered_tracks

    event_energy_gev = ak.sum(filtered_tracks["energy_gev"], axis=1)
    event_mask = event_energy_gev >= min_event_energy

    return {key: value[event_mask] for key, value in filtered_tracks.items()}
