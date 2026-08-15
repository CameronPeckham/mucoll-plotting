"""Derive common angular and transverse quantities for Pandora PFOs."""

import awkward as ak
import numpy as np


def interpret_pfos(raw_pfos):
    """Return PFO kinematics in the field convention used by workflows."""
    px_gev = raw_pfos["px"]
    py_gev = raw_pfos["py"]
    pz_gev = raw_pfos["pz"]
    energy_gev = raw_pfos["energy"]
    
    pt_gev = np.sqrt(px_gev**2 + py_gev**2)
    
    phi_deg = np.degrees(np.arctan2(py_gev, px_gev))
    theta_deg = np.degrees(np.arctan2(pt_gev, pz_gev))
    
    return {
        "phi_deg": phi_deg,
        "theta_deg": theta_deg,
        
        "pt_gev": pt_gev,
        "px_gev": px_gev,
        "py_gev": py_gev,
        "pz_gev": pz_gev,
        "energy_gev": energy_gev,
    }
