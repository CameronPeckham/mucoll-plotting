"""Compare PYTHIA variations using PFO or stable-MC event shapes."""

from pathlib import Path

import numpy as np

from uproot_plots.build import HISTOGRAM_SPECS, build_histograms
from uproot_plots.comparison_plotters import plot_event_shape_comparison


EVENT_SHAPE_NAMES = ("one_minus_thrust", "sphericity", "aplanarity", "c_parameter", "d_parameter")
EVENT_SHAPE_SPECS = {name: dict(HISTOGRAM_SPECS[name]) for name in EVENT_SHAPE_NAMES}
EVENT_SHAPE_SPECS["sphericity"]["title"] = "Linearized Sphericity"
COLLECTION_SLUGS = {"PFO": "pfo", "MC particle": "mc"}


def empty_result():
    return {
        "events_processed": 0, "events_selected": 0,
        "histograms": build_histograms(EVENT_SHAPE_SPECS),
        "accounting": {
            name: {"nonfinite": 0, "underflow": 0, "overflow": 0}
            for name in EVENT_SHAPE_NAMES
        },
    }


def accumulate_shapes(result, shapes):
    """Bin one scalar per selected event, keeping excluded entries accountable."""
    for name, spec in EVENT_SHAPE_SPECS.items():
        values = np.asarray(shapes[name], dtype=float)
        finite = np.isfinite(values)
        accounting = result["accounting"][name]
        accounting["nonfinite"] += int(np.count_nonzero(~finite))
        values = values[finite]
        accounting["underflow"] += int(np.count_nonzero(values < spec["bins"][0]))
        accounting["overflow"] += int(np.count_nonzero(values > spec["bins"][-1]))
        result["histograms"][name]["counts"] += np.histogram(values, spec["bins"])[0]


def process_sample(input_dir, collection, config):
    """Stream only the requested collection through the existing selection code."""
    # Lazy imports keep preview mode independent of ROOT I/O and event processing.
    from uproot_plots.observables.event_shapes import add_event_shapes

    if collection == "PFO":
        from uproot_plots.readers.pfo import pfo_reader as reader
        from uproot_plots.interpreters.pfo import interpret_pfos as interpret
        from uproot_plots.cuts.pfo import apply_pfo_cuts as apply_cuts
    elif collection == "MC particle":
        from uproot_plots.readers.mcparticle import mcparticle_reader as reader
        from uproot_plots.interpreters.mcparticle import interpret_mcparticles as interpret
        from uproot_plots.cuts.mcparticle import apply_mcparticle_cuts as apply_cuts
    else:
        raise ValueError(f"Unsupported collection: {collection}")

    cut_args = [config["min_theta"], config["max_theta"],
                config.get("min_obj_energy"), config.get("min_event_energy")]
    if collection == "MC particle":
        cut_args.append(config.get("neutrino_cut", True))
    result = empty_result()
    for raw in reader(input_dir, config["step_size"]):
        interpreted = interpret(raw)
        result["events_processed"] += len(interpreted["energy_gev"])
        selected = apply_cuts(interpreted, *cut_args)
        result["events_selected"] += len(selected["energy_gev"])
        accumulate_shapes(result, add_event_shapes(selected))
    return result


def _production_ids(config):
    return list(dict.fromkeys(
        item["production_id"] for group in config["parameter_groups"].values()
        for item in group["series"]
    ))


def validate_config(config, *, check_inputs=True):
    """Check the full comparison setup before spending time processing samples."""
    if not config["parameter_groups"] or not config["collections"]:
        raise ValueError("Select at least one parameter group and collection")
    if len(set(config["collections"])) != len(config["collections"]):
        raise ValueError("Collections must be unique")
    if set(config["collections"]) - COLLECTION_SLUGS.keys():
        raise ValueError("Supported collections are PFO and MC particle")
    if not 0 <= config["min_theta"] < config["max_theta"] <= 180:
        raise ValueError("Angular acceptance must lie within 0–180 degrees")
    for name, group in config["parameter_groups"].items():
        ids = [item["production_id"] for item in group["series"]]
        if not 2 <= len(ids) <= 3 or len(set(ids)) != len(ids):
            raise ValueError(f"{name}: select two or three distinct productions")
        for production_id in ids:
            production = config["productions"][production_id]
            if name not in production["parameters"]:
                raise ValueError(f"Missing {name} value for {production_id}")
    if check_inputs:
        for production_id in _production_ids(config):
            directory = Path(config["productions"][production_id]["input_dir"])
            if not directory.is_dir() or not any(directory.glob("*.root")):
                raise FileNotFoundError(f"No ROOT inputs for {production_id}: {directory}")


def render_comparisons(results, config, *, preview=False):
    """Render one grid per collection/parameter using accumulated histograms."""
    paths = []
    for collection in config["collections"]:
        for name, group in config["parameter_groups"].items():
            series = []
            for item in group["series"]:
                production_id = item["production_id"]
                value = config["productions"][production_id]["parameters"][name]
                series.append({
                    "label": f"{group['symbol']} = {value:g} · {production_id}",
                    "result": results[(production_id, collection)],
                })
            filename = (f"event_shapes_{COLLECTION_SLUGS[collection]}_{name}_"
                        f"{config['acceptance_id']}")
            if preview:
                filename = "formatting_preview_" + filename
            paths.append(plot_event_shape_comparison(
                series, EVENT_SHAPE_SPECS, config, title=group["title"],
                collection=collection, filename=filename, preview=preview,
            ))
    return paths


def run(config):
    """Process each production/collection once for this acceptance, then plot."""
    validate_config(config)
    results = {}
    for production_id in _production_ids(config):
        for collection in config["collections"]:
            print(f"Processing {production_id} / {collection} / {config['acceptance_label']}", flush=True)
            result = process_sample(config["productions"][production_id]["input_dir"], collection, config)
            results[(production_id, collection)] = result
            print(f"  processed={result['events_processed']}, selected={result['events_selected']}", flush=True)
            for name, histogram in result["histograms"].items():
                print(f"  {name}: in_range={int(histogram['counts'].sum())}, "
                      f"excluded={result['accounting'][name]}", flush=True)
    return render_comparisons(results, config)


def preview(config, output_dir):
    """Make one clearly labeled formatting PNG from deterministic synthetic data."""
    name, group = next(iter(config["parameter_groups"].items()))
    config = {**config, "collections": ["PFO"], "output_dir": output_dir,
              "parameter_groups": {name: group}}
    validate_config(config, check_inputs=False)
    rng = np.random.default_rng(20261008)
    results = {}
    beta_parameters = ((2.5, 5.5), (2.2, 4.8), (1.5, 6.0), (2.5, 3.5), (1.2, 5.0))
    for item, (size, shift) in zip(group["series"], ((10000, 0), (9500, -0.12), (10500, 0.12))):
        result = empty_result()
        result.update(events_processed=size + 100, events_selected=size)
        shapes = {
            name: rng.beta(a + shift, b, size=size) * EVENT_SHAPE_SPECS[name]["bins"][-1]
            for name, (a, b) in zip(EVENT_SHAPE_NAMES, beta_parameters)
        }
        accumulate_shapes(result, shapes)
        results[(item["production_id"], "PFO")] = result
    return render_comparisons(results, config, preview=True)[0]
