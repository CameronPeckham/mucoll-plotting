"""Histogram definitions shared by the plotting workflows."""

import numpy as np


# Each spec declares how values are reduced (per object or per event) as well
# as all binning and presentation settings needed by the plotters.
HISTOGRAM_SPECS = {
    "multiplicity": {
        "type": "multiplicity",
        "field": "energy_gev",
        "bins": np.linspace(0, 2000, 51),
        "title": "Object Multiplicity",
        "xlabel": "Objects per Event",
        "ylabel": "Events",
        # "yscale": "log"
    },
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
    "obj_pt": {
        "type": "object",
        "field": "pt_gev",
        "bins": np.linspace(0.0, 11000.0, 51),
        "title": "Object Transverse Momentum",
        "xlabel": r"$p_T$ [GeV]",
        "ylabel": "Objects",
        "yscale": "log"
    },
    "event_energy": {
        "type": "event_sum",
        "field": "energy_gev",
        "bins": np.linspace(0.0, 11000.0, 51),
        "title": "Event Total Reconstructed Energy",
        "xlabel": r"$E_{sum}$ [GeV]",
        "ylabel": "Events",
        "yscale": "log"
    },
    "event_pt": {
        "type": "event_sum",
        "field": "pt_gev",
        "bins": np.linspace(0.0, 11000.0, 51),
        "title": "Event Total Scalar Transverse Momentum",
        "xlabel": r"$S_T$ [GeV]",
        "ylabel": "Events",
        "yscale": "log"
    },
    "obj_energy_log": {
        "type": "object",
        "field": "energy_gev",
        "bins": np.geomspace(1.0, 11000.0, 51),
        "title": "Object Energy",
        "xlabel": r"$E$ [GeV]",
        "ylabel": "Objects",
        "xscale": "log",
        "yscale": "log"
    },
    "obj_pt_log": {
        "type": "object",
        "field": "pt_gev",
        "bins": np.geomspace(1.0, 11000.0, 51),
        "title": "Object Transverse Momentum",
        "xlabel": r"$p_T$ [GeV]",
        "ylabel": "Objects",
        "xscale": "log",
        "yscale": "log"            
    },
    "event_energy_log": {
        "type": "event_sum",
        "field": "energy_gev",
        "bins": np.geomspace(1.0, 11000.0, 51),
        "title": "Event Total Reconstructed Energy",
        "xlabel": r"$E_{sum}$ [GeV]",
        "ylabel": "Events",
        "xscale": "log",
        "yscale": "log"   
    },
    "event_pt_log": {
        "type": "event_sum",
        "field": "pt_gev",
        "bins": np.geomspace(1.0, 11000.0, 51),
        "title": "Event Total Scalar Transverse Momentum",
        "xlabel": r"$S_T$ [GeV]",
        "ylabel": "Events",
        "xscale": "log",
        "yscale": "log"
    },
    "one_minus_thrust": {
        "type": "event_shape",
        "field": "one_minus_thrust",
        "bins": np.linspace(0.0, 0.5, 51),
        "title": "One Minus Thrust",
        "xlabel": r"$1 - T$",
        "ylabel": "Events",
        "yscale": "log"
    },
    "sphericity": {
        "type": "event_shape",
        "field": "sphericity",
        "bins": np.linspace(0.0, 1.0, 51),
        "title": "Sphericity",
        "xlabel": r"$S$",
        "ylabel": "Events",
        "yscale": "log"
    },
    "aplanarity": {
        "type": "event_shape",
        "field": "aplanarity",
        "bins": np.linspace(0.0, 0.5, 51),
        "title": "Aplanarity",
        "xlabel": r"$A$",
        "ylabel": "Events",
        "yscale": "log"
    },
    "c_parameter": {
        "type": "event_shape",
        "field": "c_parameter",
        "bins": np.linspace(0.0, 1.0, 51),
        "title": "C-Parameter",
        "xlabel": r"$C$",
        "ylabel": "Events",
        "yscale": "log"
    },
    "d_parameter": {
        "type": "event_shape",
        "field": "d_parameter",
        "bins": np.linspace(0.0, 1.0, 51),
        "title": "D-Parameter",
        "xlabel": r"$D$",
        "ylabel": "Events",
        "yscale": "log"
    },
    "holes": {
        "type": "object",
        "field": "nholes",
        "bins": np.arange(0, 10),
        "title": "Track Holes",
        "xlabel": "Holes",
        "ylabel": "Tracks",
        "yscale": "log",
    },
    "chi2": {
        "type": "object",
        "field": "chi2",
        "bins": np.concatenate(([0.0], np.geomspace(1.0e-3, 30.0, 71))),
        "title": r"Track $\chi^2$",
        "xlabel": r"$\chi^2$",
        "ylabel": "Tracks",
        "xscale": "log",
        "yscale": "log",
    },
    "ndf": {
        "type": "object",
        "field": "ndf",
        "bins": np.arange(-0.5, 12.5, 1),
        "title": "Track NDF",
        "xlabel": "NDF",
        "ylabel": "Tracks",
        "yscale": "log",
    },
    "hits": {
        "type": "object",
        "field": "nhits",
        "bins": np.arange(-0.5, 12.5, 1),
        "title": "Track Hits",
        "xlabel": "Hits",
        "ylabel": "Tracks",
        "yscale": "log",
    },
    "reduced_chi2": {
        "type": "object",
        "field": "reduced_chi2",
        "bins": np.concatenate(([0.0], np.geomspace(1.0e-3, 5.0, 71))),
        "title": r"Track Reduced $\chi^2$",
        "xlabel": r"$\chi^2 / \mathrm{NDF}$",
        "ylabel": "Tracks",
        "xscale": "log",
        "yscale": "log",
    },
}


def build_histograms(specs):
    """Allocate an empty integer count array for every histogram spec."""
    histograms = {}
    for name, spec in specs.items():
        histograms[name] = {"counts": np.zeros(len(spec["bins"]) - 1, dtype=np.int64)}
    return histograms
