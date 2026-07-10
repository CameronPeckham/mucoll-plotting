#!/bin/bash
set -euo pipefail

REPO_DIR=/users/ccpeckha/work/mucoll/mucoll-plotting
PYTHON="$REPO_DIR/.venv/bin/python"
LOG_DIR=/users/ccpeckha/data/mucoll/ccpeckha/logs

mkdir -p "$LOG_DIR"

cd "$REPO_DIR"

for config in "$REPO_DIR"/configs/*.yaml; do
    name=$(basename "$config" .yaml)

    sbatch \
        --job-name="plots_$name" \
        --output="$LOG_DIR/%x_%j.out" \
        --error="$LOG_DIR/%x_%j.err" \
        --time=06:00:00 \
        --cpus-per-task=4 \
        --mem=80G \
        --wrap="cd $REPO_DIR && $PYTHON run_plots.py --config $config"
done
