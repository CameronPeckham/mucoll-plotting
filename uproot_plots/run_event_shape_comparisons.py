"""Compare PROD-005 with PROD-012 or PROD-013, or render a synthetic preview."""

import argparse
from pathlib import Path

import sys

# Support direct execution as well as python -m from the repository root.
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


INPUT_ROOT = Path("/users/ccpeckha/data/mucoll/ccpeckha/jobs/WWZ")
OUTPUT_ROOT = (Path(__file__).resolve().parents[2]
               / "mucoll-productions/plots/pythia_event_shapes/PROD-005_vs_PROD-013")
PREVIEW_DIR = Path(__file__).resolve().parents[1] / "previews"

PRODUCTIONS = {
    "PROD-005": {"tune_ee": 7},
    "PROD-013": {"tune_ee": 2},
}
PRODUCTIONS = {
    name: {"input_dir": INPUT_ROOT / name / "reco", "parameters": parameters}
    for name, parameters in PRODUCTIONS.items()
}

PARAMETER_GROUPS = {
    "tune_ee": {
        "series": [
            {"production_id": "PROD-005"},
            {"production_id": "PROD-013"},
        ],
        "title": "PYTHIA tune comparison", "symbol": "Tune:ee",
    },
}

COMMON_CONFIG = {
    "productions": PRODUCTIONS,
    "parameter_groups": PARAMETER_GROUPS,
    "collections": ["PFO", "MC particle"],
    "step_size": "10 MB",
    "min_obj_energy": 1,  # GeV, applied before the event-energy cut
    "min_event_energy": 10,  # GeV, evaluated independently for each collection
    "neutrino_cut": True,
    "yscale": "log",
    "dpi": 180,
}

CONFIGS = [
    {**COMMON_CONFIG, "acceptance_id": "barrel", "acceptance_label": "Barrel",
     "min_theta": 40, "max_theta": 140, "output_dir": OUTPUT_ROOT / "barrel"},
    {**COMMON_CONFIG, "acceptance_id": "barrel_endcap", "acceptance_label": "Barrel + endcaps",
     "min_theta": 10, "max_theta": 170, "output_dir": OUTPUT_ROOT / "barrel-endcap"},
]


def comparison_configs(production_id="PROD-013", *, disable_energy_cuts=False):
    """Build independent pair configurations without changing the default setup."""
    tune = {"PROD-012": 1, "PROD-013": 2}[production_id]
    productions = {
        "PROD-005": PRODUCTIONS["PROD-005"],
        production_id: {"input_dir": INPUT_ROOT / production_id / "reco",
                        "parameters": {"tune_ee": tune}},
    }
    groups = {"tune_ee": {
        **PARAMETER_GROUPS["tune_ee"],
        "series": [{"production_id": "PROD-005"}, {"production_id": production_id}],
    }}
    output_root = OUTPUT_ROOT.parent / f"PROD-005_vs_{production_id}"
    if disable_energy_cuts:
        output_root = output_root / "no_energy_cuts"
    return [
        {**config, "productions": productions, "parameter_groups": groups,
         "min_obj_energy": None if disable_energy_cuts else config["min_obj_energy"],
         "min_event_energy": None if disable_energy_cuts else config["min_event_energy"],
         "output_dir": output_root / config["output_dir"].name}
        for config in CONFIGS
    ]


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compare-production", choices=("PROD-012", "PROD-013"),
                        default="PROD-013", help="Production to compare against PROD-005")
    parser.add_argument("--disable-energy-cuts", action="store_true",
                        help="Disable both minimum object and event energy cuts")
    parser.add_argument("--preview", action="store_true",
                        help="Only render a synthetic formatting example; never open ROOT inputs")
    return parser.parse_args(argv)


def main():
    args = parse_args()
    configs = comparison_configs(args.compare_production,
                                 disable_energy_cuts=args.disable_energy_cuts)
    from uproot_plots.workflows.event_shape_comparisons import preview, run, validate_config
    if args.preview:
        preview(configs[0], PREVIEW_DIR)
        return
    # Validate both acceptances before starting the first expensive pass.
    for config in configs:
        validate_config(config)
    for config in configs:
        run(config)


if __name__ == "__main__":
    main()
