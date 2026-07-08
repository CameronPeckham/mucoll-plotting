import argparse
import yaml

from plotting.workflows import (
    track_analysis,
    workflow
)


WORKFLOW_MAP = {
    "track_analysis": track_analysis.run,
    "workflow": workflow.run
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    parser.add_argument("--workflow", action="append", dest="workflows")
    args = parser.parse_args()

    with open(args.config, "r") as f:
        config = yaml.safe_load(f)

    workflows = args.workflows or config["workflows"]

    for workflow_name in workflows:
        WORKFLOW_MAP[workflow_name](config)


if __name__ == "__main__":
    main()
