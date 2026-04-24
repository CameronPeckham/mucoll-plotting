#!/usr/bin/env python3

import argparse
import shlex
import subprocess
from pathlib import Path

import yaml

REPO_DIR = Path("/users/ccpeckha/work/bib/mucoll-plotting")
PYTHON = REPO_DIR / ".venv" / "bin" / "python"
LOG_DIR = Path("/users/ccpeckha/data/mucoll/ccpeckha/logs")
CONFIG_DIR = Path(__file__).resolve().parents[1] / "configs"
SBATCH_DEFAULTS = {
    "time": "12:00:00",
    "cpus_per_task": 8,
    "mem": "96G",
}


def parse_args():
    parser = argparse.ArgumentParser(
        description="Submit one Slurm job per workflow for all configs."
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print sbatch commands without submitting them.",
    )
    return parser.parse_args()


def load_workflows(config_path):
    with config_path.open("r", encoding="utf-8") as handle:
        config = yaml.safe_load(handle)

    workflows = config.get("workflows", [])
    if not workflows:
        raise ValueError(f"No workflows found in config: {config_path}")

    job_id = config.get("job_id", config_path.stem)
    return job_id, workflows


def build_sbatch_command(config_path, workflow, job_id):
    config_arg = f"configs/{config_path.name}"
    job_name = f"plots_{job_id}_{workflow}"
    command = " && ".join(
        [
            f"cd {shlex.quote(str(REPO_DIR))}",
            (
                f"{shlex.quote(str(PYTHON))} run_plots.py"
                f" --config {shlex.quote(config_arg)}"
                f" --workflow {shlex.quote(workflow)}"
            ),
        ]
    )

    return [
        "sbatch",
        f"--job-name={job_name}",
        f"--output={LOG_DIR}/%x_%j.out",
        f"--error={LOG_DIR}/%x_%j.err",
        f"--time={SBATCH_DEFAULTS['time']}",
        f"--cpus-per-task={SBATCH_DEFAULTS['cpus_per_task']}",
        f"--mem={SBATCH_DEFAULTS['mem']}",
        "--wrap",
        command,
    ]


def main():
    args = parse_args()

    submitted = 0
    config_paths = sorted(CONFIG_DIR.glob("*.yaml"))
    if not config_paths:
        raise ValueError(f"No config files found in {CONFIG_DIR}")

    for config_path in config_paths:
        job_id, workflows = load_workflows(config_path)

        for workflow in workflows:
            sbatch_command = build_sbatch_command(config_path, workflow, job_id)

            if args.dry_run:
                print(shlex.join(sbatch_command))
            else:
                result = subprocess.run(
                    sbatch_command,
                    check=True,
                    capture_output=True,
                    text=True,
                )
                print(result.stdout.strip())

            submitted += 1

    print(f"Submitted {submitted} workflow job(s).")


if __name__ == "__main__":
    main()
