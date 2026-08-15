"""Convert raw MC particle fields into analysis-ready kinematics."""

import awkward as ak
import numpy as np


def interpret_mcparticles(raw_mcparticles):
    """Select stable generator particles and derive energy and angles."""
    pdg = raw_mcparticles["pdg"]
    generator_status = raw_mcparticles["generator_status"]
    mass_gev = raw_mcparticles["mass"]
    px_gev = raw_mcparticles["px"]
    py_gev = raw_mcparticles["py"]
    pz_gev = raw_mcparticles["pz"]
    
    # Generator status 1 denotes stable final-state particles.
    mask = generator_status == 1

    pdg = pdg[mask]
    mass_gev = mass_gev[mask]   
    px_gev = px_gev[mask]
    py_gev = py_gev[mask]
    pz_gev = pz_gev[mask]
                
    pt_gev = np.sqrt(px_gev**2 + py_gev**2)
    energy_gev = np.sqrt(pt_gev**2 + pz_gev**2 + mass_gev**2)

    phi_deg = np.degrees(np.arctan2(py_gev, px_gev))
    theta_deg = np.degrees(np.arctan2(pt_gev, pz_gev))

    return {
        "pdg": pdg,
        
        "phi_deg": phi_deg,
        "theta_deg": theta_deg,
        
        "pt_gev": pt_gev,
        "px_gev": px_gev,
        "py_gev": py_gev,
        "pz_gev": pz_gev,
        "energy_gev": energy_gev
    }
