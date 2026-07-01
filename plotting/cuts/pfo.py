import awkward as ak
import numpy as np


def apply_pfo_cuts(
        pfos, 
        min_theta,
        max_theta,
        min_obj_energy,
        min_event_energy    
):
    # object-level cut
    theta_deg = pfos["theta_deg"]
    obj_energy_gev = pfos["energy_gev"]
        
    object_mask = (
        (theta_deg > min_theta)
        & (theta_deg < max_theta)
        & (obj_energy_gev > min_obj_energy)
    )

    filtered_pfos = {key: value[object_mask] for key, value in pfos.items()}
    
    # event-level cut
    event_energy_gev = ak.sum(filtered_pfos["energy_gev"], axis=1)
    event_mask = event_energy_gev > min_event_energy

    final_pfos = {key: value[event_mask] for key, value in filtered_pfos.items()}

    return final_pfos