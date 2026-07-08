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
    # object-level cut
    theta_deg = tracks["theta_deg"]
    obj_energy_gev = tracks["energy_gev"]
    nholes = tracks["nholes"]
    nhits = tracks["nhits"]
    
    object_mask = ak.ones_like(theta_deg, dtype=bool)

    if min_theta is not None:
        object_mask = object_mask & (theta_deg > min_theta)

    if max_theta is not None:
        object_mask = object_mask & (theta_deg < max_theta)

    if min_obj_energy is not None:
        object_mask = object_mask & (obj_energy_gev > min_obj_energy)

    if max_holes is not None:
        object_mask = object_mask & (nholes < max_holes)

    if max_reduced_chi2 is not None:
        reduced_chi2 = tracks["chi2"] / tracks["ndf"]
        object_mask = object_mask & (reduced_chi2 < max_reduced_chi2)

    if min_hits is not None:
        object_mask = object_mask & (nhits > min_hits)

    filtered_tracks = {key: value[object_mask] for key, value in tracks.items()}
    
    # event-level cut
    event_energy_gev = ak.sum(filtered_tracks["energy_gev"], axis=1)
    event_mask = ak.ones_like(event_energy_gev, dtype=bool)

    if min_event_energy is not None:
        event_mask = event_mask & (event_energy_gev > min_event_energy)

    final_tracks = {key: value[event_mask] for key, value in filtered_tracks.items()}

    return final_tracks
