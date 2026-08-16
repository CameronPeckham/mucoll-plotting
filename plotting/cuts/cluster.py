"""Object- and event-level selections for reconstructed clusters."""

import awkward as ak


def apply_cluster_cuts(
        clusters, 
        min_theta,
        max_theta,
        min_obj_energy,
        min_event_energy    
):
    """Apply angular/energy cuts while preserving jagged event structure."""
    # Object masks filter entries inside each event.
    theta_deg = clusters["theta_deg"]
    obj_energy_gev = clusters["energy_gev"]
        
    object_mask = (theta_deg >= min_theta) & (theta_deg <= max_theta)

    if min_obj_energy is not None:
        object_mask = object_mask & (obj_energy_gev >= min_obj_energy)

    filtered_clusters = {key: value[object_mask] for key, value in clusters.items()}
    
    # Event masks filter whole events after the object selection.
    if min_event_energy is None:
        return filtered_clusters

    event_energy_gev = ak.sum(filtered_clusters["energy_gev"], axis=1)
    event_mask = event_energy_gev >= min_event_energy

    return {key: value[event_mask] for key, value in filtered_clusters.items()}
