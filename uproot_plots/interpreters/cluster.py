"""Convert raw cluster positions and energies into common kinematic fields."""

import awkward as ak
import numpy as np


def interpret_clusters(raw_clusters):
    """Treat clusters as massless objects directed from the origin."""
    x_mm = raw_clusters["x"]
    y_mm = raw_clusters["y"]
    z_mm = raw_clusters["z"]
    energy_gev = raw_clusters["energy"]

    r_mm = np.sqrt(x_mm**2 + y_mm**2 + z_mm**2)
    rt_mm = np.sqrt(x_mm**2 + y_mm**2)
    
    phi_deg = np.degrees(np.arctan2(y_mm, x_mm))
    theta_deg = np.degrees(np.arctan2(rt_mm, z_mm))
    
    # A cluster has an energy and position but no measured momentum. Under the
    # massless approximation, its momentum magnitude equals its energy and its
    # position supplies the direction.
    valid_r = r_mm > 0
    # Substitute a harmless denominator before masking origin-valued clusters.
    safe_r = ak.where(valid_r, r_mm, 1.0)
    px_gev = ak.where(valid_r, energy_gev * x_mm / safe_r, 0.0)
    py_gev = ak.where(valid_r, energy_gev * y_mm / safe_r, 0.0)
    pz_gev = ak.where(valid_r, energy_gev * z_mm / safe_r, 0.0)
    
    pt_gev = np.sqrt(px_gev**2 + py_gev**2)
    
    return {
        "phi_deg": phi_deg,
        "theta_deg": theta_deg,
        
        "pt_gev": pt_gev,
        "px_gev": px_gev,
        "py_gev": py_gev,
        "pz_gev": pz_gev,
        "energy_gev": energy_gev,
    }
