import awkward as ak
import numpy as np

from plotting.builders.track import TrackBuilder
from plotting.plotters.histograms import plot_2d_histogram_counts_grid


def _flatten(values):
    return ak.to_numpy(ak.flatten(values))


def run(root_file, output_dir, job_id, theta_cut, energy_cut, max_track_pt=None, config=None):
    builder = TrackBuilder(theta_cut=theta_cut, energy_cut=energy_cut, max_pt=max_track_pt)

    omega_bins = np.logspace(-7, np.log10(0.005), 51)
    momentum_bins = np.linspace(0.0, 11000.0, 51)

    plots = [
        {
            "ykey": "E",
            "ybins": momentum_bins,
            "file_name": "track_omega_energy",
            "title": r"Track Absolute Curvature vs Energy",
            "ylabel": r"$E$ [GeV]",
        },
        {
            "ykey": "pt",
            "ybins": momentum_bins,
            "file_name": "track_omega_pt",
            "title": r"Track Absolute Curvature vs Transverse Momentum",
            "ylabel": r"$p_T$ [GeV]",
        },
    ]

    counts_by_plot = {
        plot["file_name"]: np.zeros(
            (len(omega_bins) - 1, len(plot["ybins"]) - 1),
            dtype=np.int64,
        )
        for plot in plots
    }

    for chunk in builder.iter_parameters(root_file):
        omega = np.abs(_flatten(chunk["omega"]))

        for plot in plots:
            yvalues = _flatten(chunk[plot["ykey"]])
            mask = np.isfinite(omega) & np.isfinite(yvalues)
            counts, _, _ = np.histogram2d(
                omega[mask],
                yvalues[mask],
                bins=(omega_bins, plot["ybins"]),
            )
            counts_by_plot[plot["file_name"]] += counts.astype(np.int64)

    plot_inputs = [
        {
            "counts": counts_by_plot[plot["file_name"]],
            "xbins": omega_bins,
            "ybins": plot["ybins"],
            "title": plot["title"],
            "xlabel": r"$|\omega|$ [mm$^{-1}$]",
            "ylabel": plot["ylabel"],
            "xscale": "log",
            "zlabel": "Tracks",
            "zscale": "log",
        }
        for plot in plots
    ]

    plot_2d_histogram_counts_grid(
        plots=plot_inputs,
        output_dir=output_dir,
        filename=f"track_parameter_correlations_{job_id}",
    )
