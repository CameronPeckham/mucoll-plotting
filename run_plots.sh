#!/bin/bash
# Submit one Slurm plotting job for every YAML file in configs/.
set -euo pipefail

REPO_DIR=/users/ccpeckha/work/mucoll/mucoll-plotting
PYTHON="$REPO_DIR/.venv/bin/python"
LOG_DIR=/users/ccpeckha/data/mucoll/ccpeckha/logs

mkdir -p "$LOG_DIR"

cd "$REPO_DIR"

for config in "$REPO_DIR"/configs/*.yaml; do
    name=$(basename "$config" .yaml)

    # Slurm expands %x and %j to the job name and job ID, respectively.
    sbatch \
        --job-name="plots_$name" \
        --output="$LOG_DIR/%x_%j.out" \
        --error="$LOG_DIR/%x_%j.err" \
        --time=06:00:00 \
        --cpus-per-task=4 \
        --mem=80G \
        --wrap="cd $REPO_DIR && $PYTHON run_plots.py --config $config"
done
