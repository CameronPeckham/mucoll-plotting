"""Command-line entry point for configured plotting workflows."""

import argparse

import yaml

from plotting.workflows.overlay import run as run_overlay
from plotting.workflows.track_analysis import run as run_track_analysis


WORKFLOW_MAP = {
    "overlay": run_overlay,
    "track_analysis": run_track_analysis,
}


def main():
    """Load a YAML configuration and run its requested workflows in order."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True, help="Path to a plotting YAML file")
    parser.add_argument(
        "--workflow",
        action="append",
        help="Workflow to run; repeat to override the configuration's workflow list",
    )
    args = parser.parse_args()

    with open(args.config, "r") as f:
        config = yaml.safe_load(f)

    # Command-line selections replace, rather than extend, the configured list.
    workflows = args.workflow or config["workflows"]
    print(f"Config: {args.config}", flush=True)
    print(f"Input directory: {config['input_dir']}", flush=True)
    print(f"Output directory: {config['output_dir']}", flush=True)
    print(f"Workflows: {', '.join(workflows)}", flush=True)

    for name in workflows:
        workflow = WORKFLOW_MAP.get(name)
        if workflow is None:
            raise ValueError(f"Unknown workflow: {name}")

        print(f"Running workflow: {name}", flush=True)
        workflow(config)


if __name__ == "__main__":
    main()
