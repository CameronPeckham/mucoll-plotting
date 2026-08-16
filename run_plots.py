"""Configure and run plotting workflows."""

from pathlib import Path
from plotting.workflows.overlay import run as run_overlay
from plotting.workflows.track_analysis import run as run_track_analysis


# --- Paths ------------------------------------------------------------------

# Oscar
OSCAR_DATA_DIR = Path("/users/ccpeckha/data/mucoll/ccpeckha")
# Directory containing reconstruction EDM4hep ROOT files produced by the
# MuonColliderSoft mucoll-benchmarks simulation chain using the MAIA
# detector configuration.
OSCAR_RECO_DIR = OSCAR_DATA_DIR / "jobs" / "bib_full" / "reco"
# Contains angular acceptance configuration directories.
OSCAR_OUTPUT_ROOT = OSCAR_DATA_DIR / "plots" / "bib_full"

# Local laptop
LOCAL_DATA_DIR = Path("/Users/cameronpeckham/Documents/Research/mucoll")
LOCAL_RECO_DIR = LOCAL_DATA_DIR / "jobs" / "bib_full" / "reco"
LOCAL_OUTPUT_ROOT = LOCAL_DATA_DIR / "plots" / "bib_full"

# The Oscar data directory is available on Oscar login and compute nodes.
RUNNING_ON_OSCAR = OSCAR_DATA_DIR.is_dir()

if RUNNING_ON_OSCAR:
    INPUT_DIR = OSCAR_RECO_DIR
    OUTPUT_ROOT = OSCAR_OUTPUT_ROOT
    SYSTEM_NAME = "Oscar"
else:
    INPUT_DIR = LOCAL_RECO_DIR
    OUTPUT_ROOT = LOCAL_OUTPUT_ROOT
    SYSTEM_NAME = "local laptop"

# --- Shared plotting configuration -------------------------------------------

COMMON_CONFIG = {
    "input_dir": str(INPUT_DIR),
    "step_size": "10 MB", # size of each Uproot batch

    "min_obj_energy": None, # GeV
    "min_event_energy": None, # GeV
    "neutrino_cut": True, # for Monte Carlo particles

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
    "job_id": "bib_full_B",
    "min_theta": 40,
    "max_theta": 140,
}

BARREL_ENDCAP_CONFIG = {
    **COMMON_CONFIG,
    "output_dir": str(OUTPUT_ROOT / "barrel-endcap"),
    "job_id": "bib_full_BE",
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
    "track_analysis": run_track_analysis
}


def run_workflows(config):
    """Run each workflow selected by one configuration."""

    output_dir = Path(config["output_dir"])
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"--- Configuration: {config['job_id']} ---")
    print(f"System: {SYSTEM_NAME}", flush=True)
    print(f"Input directory: {INPUT_DIR}", flush=True)
    print(f"Output directory: {output_dir}", flush=True)
    print(f"Workflows: {', '.join(config['workflows'])}", flush=True)

    print("Configuration:", flush=True)
    for name, value in config.items():
        print(f"  {name}: {value}", flush=True)

    for name in config["workflows"]:
        workflow = WORKFLOW_MAP.get(name)
        if workflow is None:
            raise ValueError(f"Unknown workflow: {name}")

        print(f"Running workflow: {name}", flush=True)
        workflow(config)

    print("All workflows completed successfully.", flush=True)
    print(" ")


def main():
    """Run every angular acceptance configuration."""
    for config in CONFIGS:
        run_workflows(config)


if __name__ == "__main__":
    main()