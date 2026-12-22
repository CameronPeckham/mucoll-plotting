"""Overlay MC energy, angles, and multiplicity for the PYTHIA tune productions."""

import json
from pathlib import Path

import sys

# Support direct execution as well as python -m from the repository root.
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import awkward as ak
import numpy as np

from uproot_plots.build import HISTOGRAM_SPECS, build_histograms
from uproot_plots.comparison_plotters import normalized_counts
from uproot_plots.cuts.mcparticle import apply_mcparticle_cuts
from uproot_plots.interpreters.mcparticle import interpret_mcparticles
from uproot_plots.plotters import plot_overlay_histogram_grid
from uproot_plots.readers.mcparticle import mcparticle_reader


INPUT_ROOT = Path("/users/ccpeckha/data/mucoll/ccpeckha/jobs/WWZ")
OUTPUT_ROOT = (Path(__file__).resolve().parents[2]
               / "mucoll-productions/plots/pythia_mc_distributions")
TUNES = {"PROD-005": 7, "PROD-012": 1, "PROD-013": 2}
GROUPS = {
    "energy_distributions": ["obj_energy", "obj_pt", "event_energy", "event_pt",
                             "obj_energy_log", "obj_pt_log", "event_energy_log", "event_pt_log"],
    "angle_distributions": ["theta", "phi"],
    "multiplicity": ["multiplicity"],
}
SPECS = {name: dict(HISTOGRAM_SPECS[name]) for names in GROUPS.values() for name in names}
# Use 50 bins over the requested range, independently of the collection overlays.
SPECS["multiplicity"]["bins"] = np.linspace(0, 200, 51)
SPECS["multiplicity"].update(title="MC Particle Multiplicity", xlabel="MC Particles per Event",
                             xlim=(0, 200))
for name in ("event_energy", "event_energy_log"):
    SPECS[name]["title"] = "Event Total Visible MC Energy"
for spec in SPECS.values():
    spec["ylabel"] = "Normalized count"


def configurations():
    for cut_name, min_obj, min_event in [("standard_cuts", 1, 10),
                                          ("no_energy_cuts", None, None)]:
        for acceptance, low, high in [("barrel", 40, 140), ("barrel-endcap", 10, 170)]:
            yield {"cut_name": cut_name, "acceptance": acceptance,
                   "min_theta": low, "max_theta": high,
                   "min_obj_energy": min_obj, "min_event_energy": min_event}


def empty_result():
    return {"events_processed": 0, "events_selected": 0,
            "histograms": build_histograms(SPECS),
            "accounting": {name: {"nonfinite": 0, "underflow": 0, "overflow": 0}
                           for name in SPECS}}


def accumulate(result, selected):
    """Record all exclusions, including soft entries below logarithmic bin edges."""
    result["events_selected"] += len(selected["energy_gev"])
    for name, spec in SPECS.items():
        field = selected[spec["field"]]
        if spec["type"] == "object":
            values = ak.to_numpy(ak.flatten(field, axis=None))
        elif spec["type"] == "event_sum":
            values = ak.to_numpy(ak.sum(field, axis=1))
        else:
            values = ak.to_numpy(ak.num(field, axis=1))
        finite = np.isfinite(values)
        accounting = result["accounting"][name]
        accounting["nonfinite"] += int(np.count_nonzero(~finite))
        values = values[finite]
        accounting["underflow"] += int(np.count_nonzero(values < spec["bins"][0]))
        accounting["overflow"] += int(np.count_nonzero(values > spec["bins"][-1]))
        result["histograms"][name]["counts"] += np.histogram(values, spec["bins"])[0]


def process_sample(input_dir, configs):
    """Read each production once, filling all four acceptance/cut selections."""
    results = [empty_result() for _ in configs]
    for raw in mcparticle_reader(input_dir, "10 MB"):
        particles = interpret_mcparticles(raw)
        for result, config in zip(results, configs):
            result["events_processed"] += len(particles["energy_gev"])
            selected = apply_mcparticle_cuts(
                particles, config["min_theta"], config["max_theta"],
                config["min_obj_energy"], config["min_event_energy"], True)
            accumulate(result, selected)
    return results


def serializable_result(result):
    return {**result, "histograms": {
        name: {"counts": histogram["counts"].tolist(), "bins": SPECS[name]["bins"].tolist()}
        for name, histogram in result["histograms"].items()}}


def main():
    configs = list(configurations())
    for production in TUNES:
        directory = INPUT_ROOT / production / "reco"
        if not directory.is_dir() or not any(directory.glob("*.root")):
            raise FileNotFoundError(f"No ROOT inputs: {directory}")
    results = {}
    for production in TUNES:
        print(f"Processing {production} / stable visible MC particles", flush=True)
        results[production] = process_sample(INPUT_ROOT / production / "reco", configs)
        for config, result in zip(configs, results[production]):
            print(f"  {config['cut_name']} / {config['acceptance']}: "
                  f"processed={result['events_processed']}, selected={result['events_selected']}",
                  flush=True)

    for alternative in ("PROD-012", "PROD-013"):
        for index, config in enumerate(configs):
            output_dir = (OUTPUT_ROOT / f"PROD-005_vs_{alternative}"
                          / config["cut_name"] / config["acceptance"])
            histograms = {}
            for production in ("PROD-005", alternative):
                label = f"Tune:ee = {TUNES[production]} · {production} · MC"
                histograms[label] = {
                    name: {"counts": normalized_counts(hist["counts"], SPECS[name]["bins"])}
                    for name, hist in results[production][index]["histograms"].items()}
            for group, names in GROUPS.items():
                plot_overlay_histogram_grid(
                    histograms, SPECS, names, output_dir, f"{group}_mc_tune_ee")
            summary = {"selection": {**config, "generator_status": 1, "remove_neutrinos": True},
                       "normalization": "Each histogram divided by its own finite in-range count; no bin-width division.",
                       "log_energy_min_gev": 1,
                       "productions": {p: serializable_result(results[p][index])
                                       for p in ("PROD-005", alternative)}}
            (output_dir / "histograms.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    main()
