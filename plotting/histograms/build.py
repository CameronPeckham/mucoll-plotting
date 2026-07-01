import numpy as np


HISTOGRAM_SPECS = {
    # "multiplicity": {
    #     "type": "object",
    #     "field": "",
    #     "bins": np.linspace(0, 200, 51),
    #     "title": "Object Multiplicity",
    #     "xlabel": "Objects per Event",
    #     "ylabel": "Events",
    #     "yscale": "log"
    # },
    "phi": {
        "type": "object",
        "field": "phi_deg",
        "bins": np.linspace(-180, 180, 51),
        "title": "Azimuthal Angle",
        "xlabel": r"$\phi$ [deg]",
        "ylabel": "Objects"
    },
    "theta": {
        "type": "object",
        "field": "theta_deg",
        "bins": np.linspace(0, 180, 51),
        "title": "Polar Angle",
        "xlabel": r"$\theta$ [deg]",
        "ylabel": "Objects"
    },
    "obj_energy": {
        "type": "object",
        "field": "energy_gev",
        "bins": np.linspace(0.0, 11000.0, 51),
        "title": "Object Energy",
        "xlabel": r"$E$ [GeV]",
        "ylabel": "Objects",
        "yscale": "log"
    },
    # "obj_energy_log": {
    #     "type": "object",
    #     "field": "energy_gev",
    #     "bins": np.geomspace(1.0, 11000.0, 51),
    #     "title": "Object Energy",
    #     "xlabel": r"$E$ [GeV]",
    #     "ylabel": "Objects",
    #     "xscale": "log",
    #     "yscale": "log"
    # },
    "obj_pt": {
        "type": "object",
        "field": "pt_gev",
        "bins": np.linspace(0.0, 11000.0, 51),
        "title": "Object Transverse Momentum",
        "xlabel": r"$p_T$ [GeV]",
        "ylabel": "Objects",
        "yscale": "log"
    },
    # "obj_pt_log": {
    #     "type": "object",
    #     "field": "pt_gev",
    #     "bins": np.geomspace(1.0, 11000.0, 51),
    #     "title": "Object Transverse Momentum",
    #     "xlabel": r"$p_T$ [GeV]",
    #     "ylabel": "Objects",
    #     "xscale": "log",
    #     "yscale": "log"            
    # },
    "event_energy": {
        "type": "event_sum",
        "field": "energy_gev",
        "bins": np.linspace(0.0, 11000.0, 51),
        "title": "Event Total Reconstructed Energy",
        "xlabel": r"$E_{sum}$ [GeV]",
        "ylabel": "Events",
        "yscale": "log"
    },
    # "event_energy_log": {
    #     "type": "event_sum",
    #     "field": "energy_gev",
    #     "bins": np.geomspace(1.0, 11000.0, 51),
    #     "title": "Event Total Reconstructed Energy",
    #     "xlabel": r"$E_{sum}$ [GeV]",
    #     "ylabel": "Events",
    #     "xscale": "log",
    #     "yscale": "log"   
    # },
    "event_pt": {
        "type": "event_sum",
        "field": "pt_gev",
        "bins": np.linspace(0.0, 11000.0, 51),
        "title": "Event Total Scalar Transverse Momentum",
        "xlabel": r"$S_T$ [GeV]",
        "ylabel": "Events",
        "yscale": "log"
    },
    # "event_pt_log": {
    #     "type": "event_sum",
    #     "field": "pt_gev",
    #     "bins": np.geomspace(1.0, 11000.0, 51),
    #     "title": "Event Total Scalar Transverse Momentum",
    #     "xlabel": r"$S_T$ [GeV]",
    #     "ylabel": "Events",
    #     "xscale": "log",
    #     "yscale": "log"
    # },
    # "one_minus_thrust": {
    #     "type": "event_shape",
    #     "field": "",
    #     "bins": np.linspace(0.0, 0.5, 51),
    #     "title": "One Minus Thrust",
    #     "xlabel": r"$1 - T$",
    #     "ylabel": "Events",
    #     "yscale": "log"
    # },
    # "sphericity": {
    #     "type": "event_shape",
    #     "field": "",
    #     "bins": np.linspace(0.0, 1.0, 51),
    #     "title": "Sphericity",
    #     "xlabel": r"$S$",
    #     "ylabel": "Events",
    #     "yscale": "log"
    # },
    # "aplanarity": {
    #     "type": "event_shape",
    #     "field": "",
    #     "bins": np.linspace(0.0, 0.5, 51),
    #     "title": "Aplanarity",
    #     "xlabel": r"$A$",
    #     "ylabel": "Events",
    #     "yscale": "log"
    # },
    # "c_parameter": {
    #     "type": "event_shape",
    #     "field": "",
    #     "bins": np.linspace(0.0, 1.0, 51),
    #     "title": "C-Parameter",
    #     "xlabel": r"$C$",
    #     "ylabel": "Events",
    #     "yscale": "log"
    # },
    # "d-parameter": {
    #     "type": "event_shape",
    #     "field": "",
    #     "bins": np.linspace(0.0, 1.0, 51),
    #     "title": "D-Parameter",
    #     "xlabel": r"$D$",
    #     "ylabel": "Events",
    #     "yscale": "log"
    # }
}


def build_histograms(specs):
    histograms = {}
    for name, spec in specs.items():
        histograms[name] = {"counts": np.zeros(len(spec["bins"]) - 1, dtype=np.int64)}
    return histograms
