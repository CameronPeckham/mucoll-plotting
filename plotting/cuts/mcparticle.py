import awkward as ak
import numpy as np


def apply_mcparticle_cuts(
        mcparticles, 
        min_theta,
        max_theta,
        min_obj_energy,
        min_event_energy,
        remove_neutrinos    
):
    # object-level cut
    theta_deg = mcparticles["theta_deg"]
    obj_energy_gev = mcparticles["energy_gev"]
        
    object_mask = (
        (theta_deg > min_theta)
        & (theta_deg < max_theta)
        & (obj_energy_gev > min_obj_energy)
    )

    if remove_neutrinos:
        abs_pdg = np.abs(mcparticles["pdg"])
        neutrino_cut = (abs_pdg != 12) & (abs_pdg != 14) & (abs_pdg != 16)
        object_mask = object_mask & neutrino_cut

    filtered_mcparticles = {key: value[object_mask] for key, value in mcparticles.items()}
    
    # event-level cut
    event_energy_gev = ak.sum(filtered_mcparticles["energy_gev"], axis=1)
    event_mask = event_energy_gev > min_event_energy

    final_mcparticles = {key: value[event_mask] for key, value in filtered_mcparticles.items()}

    return final_mcparticles