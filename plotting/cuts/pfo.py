"""Object- and event-level selections for particle-flow objects."""

import awkward as ak


def apply_pfo_cuts(
        pfos, 
        min_theta,
        max_theta,
        min_obj_energy,
        min_event_energy    
):
    """Apply angular/energy cuts while preserving jagged event structure."""
    # Object masks filter entries inside each event.
    theta_deg = pfos["theta_deg"]
    obj_energy_gev = pfos["energy_gev"]
        
    object_mask = (theta_deg >= min_theta) & (theta_deg <= max_theta)

    if min_obj_energy is not None:
        object_mask = object_mask & (obj_energy_gev >= min_obj_energy)

    filtered_pfos = {key: value[object_mask] for key, value in pfos.items()}
    
    # Event masks filter whole events after the object selection.
    if min_event_energy is None:
        return filtered_pfos
    
    event_energy_gev = ak.sum(filtered_pfos["energy_gev"], axis=1)
    event_mask = event_energy_gev >= min_event_energy

    return {key: value[event_mask] for key, value in filtered_pfos.items()}
