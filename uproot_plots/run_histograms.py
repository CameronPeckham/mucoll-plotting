"""Configure and run histogram workflows."""

from pathlib import Path

import sys

# Support direct execution as well as python -m from the repository root.
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from uproot_plots.workflows.overlay import run as run_overlay
from uproot_plots.workflows.track_analysis import run as run_track_analysis


# --- Paths ------------------------------------------------------------------

INPUT_DIR = "/users/ccpeckha/data/mucoll/ccpeckha/jobs/WWZ/PROD-006/reco"
OUTPUT_ROOT = Path("/users/ccpeckha/work/mucoll/mucoll-productions/plots/PROD-006")

# --- Shared histogram configuration ------------------------------------------

COMMON_CONFIG = {
    "input_dir": INPUT_DIR,
    "step_size": "10 MB",  # size of each Uproot batch
    "min_obj_energy": 1,  # GeV
    "min_event_energy": 10,  # GeV
    "neutrino_cut": True,  # for Monte Carlo particles
    "track_state_location": "interaction_point",
    "track_max_holes": None,
    "track_max_reduced_chi2": None,
    "track_min_hits": None,
    "workflows": [
        "overlay",
        "track_analysis",
    ],
}

# --- Angular acceptance configurations ---------------------------------------

BARREL_CONFIG = {
    **COMMON_CONFIG,
    "output_dir": str(OUTPUT_ROOT / "barrel"),
    "job_id": "WWZ_100_B",
    "min_theta": 40,
    "max_theta": 140,
}

BARREL_ENDCAP_CONFIG = {
    **COMMON_CONFIG,
    "output_dir": str(OUTPUT_ROOT / "barrel-endcap"),
    "job_id": "WWZ_100_BE",
    "min_theta": 10,
    "max_theta": 170,
}

CONFIGS = [
    BARREL_CONFIG,
    BARREL_ENDCAP_CONFIG,
]

# --- Run configurations ------------------------------------------------------

WORKFLOW_MAP = {
    "overlay": run_overlay,
    "track_analysis": run_track_analysis,
}


def run_workflows(config):
    """Run each workflow selected by one configuration."""

    workflow_names = config["workflows"]
    for name in workflow_names:
        if name not in WORKFLOW_MAP:
            raise ValueError(f"Unknown workflow: {name}")

    Path(config["output_dir"]).mkdir(parents=True, exist_ok=True)

    print(f"--- Configuration: {config['job_id']} ---", flush=True)
    for name, value in config.items():
        print(f"  {name}: {value}", flush=True)

    for name in workflow_names:
        print(f"Running workflow: {name}", flush=True)
        WORKFLOW_MAP[name](config)

    print("All workflows completed successfully.\n", flush=True)


def main():
    """Run every angular acceptance configuration."""
    for config in CONFIGS:
        run_workflows(config)


if __name__ == "__main__":
    main()
