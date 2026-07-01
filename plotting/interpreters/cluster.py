import awkward as ak
import numpy as np


def interpret_clusters(raw_clusters):
    x_mm = raw_clusters["x"]
    y_mm = raw_clusters["y"]
    z_mm = raw_clusters["z"]
    energy_gev = raw_clusters["energy"]

    r_mm = np.sqrt(x_mm**2 + y_mm**2 + z_mm**2)
    rt_mm = np.sqrt(x_mm**2 + y_mm**2)
    
    phi_deg = np.degrees(np.arctan2(y_mm, x_mm))
    theta_deg = np.degrees(np.arctan2(rt_mm, z_mm))
    
    # assuming massless clusters
    valid_r = r_mm > 0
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