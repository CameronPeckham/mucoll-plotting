import argparse
import yaml

from plotting.workflows import (
    angle_distributions,
    event_shapes,
    energy_distributions
)


WORKFLOW_MAP = {
    "angle_distributions": angle_distributions.run,
    "event_shapes": event_shapes.run,
    "energy_distributions": energy_distributions.run
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    args = parser.parse_args()

    with open(args.config, "r") as f:
        config = yaml.safe_load(f)

    root_file = config["input_file"]
    output_dir = config["output_dir"]
    job_id = config["job_id"]
    theta_cut = config.get("theta_cut", None)

    for workflow_name in config["workflows"]:
        if workflow_name not in WORKFLOW_MAP:
            raise ValueError(f"Unknown workflow: {workflow_name}")

        WORKFLOW_MAP[workflow_name](root_file, output_dir, job_id, theta_cut)


if __name__ == "__main__":
    main()