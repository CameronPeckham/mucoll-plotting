import argparse

import yaml

from plotting.workflows.overlay import run as run_overlay
from plotting.workflows.track_analysis import run as run_track_analysis


WORKFLOW_MAP = {
    "overlay": run_overlay,
    "track_analysis": run_track_analysis,
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    parser.add_argument("--workflow", action="append")
    args = parser.parse_args()

    with open(args.config, "r") as f:
        config = yaml.safe_load(f)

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
