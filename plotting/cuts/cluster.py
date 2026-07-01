import awkward as ak
import numpy as np


def apply_cluster_cuts(
        clusters, 
        min_theta,
        max_theta,
        min_obj_energy,
        min_event_energy    
):
    # object-level cut
    theta_deg = clusters["theta_deg"]
    obj_energy_gev = clusters["energy_gev"]
        
    object_mask = (
        (theta_deg > min_theta)
        & (theta_deg < max_theta)
        & (obj_energy_gev > min_obj_energy)
    )

    filtered_clusters = {key: value[object_mask] for key, value in clusters.items()}
    
    # event-level cut
    event_energy_gev = ak.sum(filtered_clusters["energy_gev"], axis=1)
    event_mask = event_energy_gev > min_event_energy

    final_clusters = {key: value[event_mask] for key, value in filtered_clusters.items()}

    return final_clusters