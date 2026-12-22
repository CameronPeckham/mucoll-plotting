"""Object- and event-level selections for generator particles."""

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
    """Apply acceptance, energy, and optional neutrino selections."""
    # Object masks filter entries inside each event.
    theta_deg = mcparticles["theta_deg"]
    obj_energy_gev = mcparticles["energy_gev"]
        
    object_mask = (theta_deg >= min_theta) & (theta_deg <= max_theta)

    if min_obj_energy is not None:
        object_mask = object_mask & (obj_energy_gev >= min_obj_energy)

    if remove_neutrinos:
        # Remove all three neutrino flavors and their antiparticles.
        abs_pdg = np.abs(mcparticles["pdg"])
        neutrino_cut = (abs_pdg != 12) & (abs_pdg != 14) & (abs_pdg != 16)
        object_mask = object_mask & neutrino_cut

    filtered_mcparticles = {key: value[object_mask] for key, value in mcparticles.items()}
    
    # Event energy is evaluated only from objects that survived the cuts above.
    if min_event_energy is None:
        return filtered_mcparticles

    event_energy_gev = ak.sum(filtered_mcparticles["energy_gev"], axis=1)
    event_mask = event_energy_gev >= min_event_energy

    return {key: value[event_mask] for key, value in filtered_mcparticles.items()}
