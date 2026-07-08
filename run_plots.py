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


def normalize_config(value):
    if isinstance(value, dict):
        return {key: normalize_config(item) for key, item in value.items()}

    if isinstance(value, list):
        return [normalize_config(item) for item in value]

    if isinstance(value, str) and value.strip().lower() in {"none", "null", "~"}:
        return None

    return value


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    parser.add_argument("--workflow", action="append", dest="workflows")
    args = parser.parse_args()

    with open(args.config, "r") as f:
        config = normalize_config(yaml.safe_load(f))

    workflows = args.workflows or config["workflows"]

    for workflow_name in workflows:
        WORKFLOW_MAP[workflow_name](config)


if __name__ == "__main__":
    main()
