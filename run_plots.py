import argparse
import yaml

from plotting.workflows import (
    angle_distributions,
    event_shape_energy_correlations,
    event_shape_visible_energy_detail_correlations,
    event_shapes,
    energy_distributions,
    multiplicity,
    summary_readme,
    track_parameter_correlations,
    visible_energy_detail,
)


WORKFLOW_MAP = {
    "angle_distributions": angle_distributions.run,
    "event_shape_energy_correlations": event_shape_energy_correlations.run,
    "event_shape_visible_energy_detail_correlations": (
        event_shape_visible_energy_detail_correlations.run
    ),
    "event_shapes": event_shapes.run,
    "energy_distributions": energy_distributions.run,
    "multiplicity": multiplicity.run,
    "summary_readme": summary_readme.run,
    "track_parameter_correlations": track_parameter_correlations.run,
    "visible_energy_detail": visible_energy_detail.run,
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    parser.add_argument(
        "--workflow",
        action="append",
        dest="workflows",
        help="Run only the named workflow. Repeat to run multiple workflows.",
    )
    args = parser.parse_args()

    with open(args.config, "r") as f:
        config = yaml.safe_load(f)

    root_file = config["input_file"]
    output_dir = config["output_dir"]
    job_id = config["job_id"]
    theta_cut = config.get("theta_cut", None)
    energy_cut = config.get("energy_cut", None)
    max_track_pt = config.get("max_track_pt", None)

    workflows = args.workflows or config["workflows"]

    for workflow_name in workflows:
        if workflow_name not in WORKFLOW_MAP:
            raise ValueError(f"Unknown workflow: {workflow_name}")

        WORKFLOW_MAP[workflow_name](
            root_file,
            output_dir,
            job_id,
            theta_cut,
            energy_cut,
            max_track_pt,
            config,
        )


if __name__ == "__main__":
    main()
