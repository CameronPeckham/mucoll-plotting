import awkward as ak
import numpy as np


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
    reduced_chi2 = tracks["reduced_chi2"]
    nholes = tracks["nholes"]
    nhits = tracks["nhits"]
    
    object_mask = (
        (theta_deg > min_theta)
        & (theta_deg < max_theta)
        & (obj_energy_gev > min_obj_energy)
        & (nholes < max_holes)
        & (reduced_chi2 < max_reduced_chi2)
        & (nhits > min_hits)
    )

    filtered_tracks = {key: value[object_mask] for key, value in tracks.items()}
    
    # event-level cut
    event_energy_gev = ak.sum(filtered_tracks["energy_gev"], axis=1)
    event_mask = event_energy_gev > min_event_energy

    final_tracks = {key: value[event_mask] for key, value in filtered_tracks.items()}

    return final_tracks