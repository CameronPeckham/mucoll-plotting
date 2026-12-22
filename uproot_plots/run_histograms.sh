#!/usr/bin/env bash
# Submit the current run_histograms.py configuration to Slurm.
set -euo pipefail

# --- Configuration ----------------------------------------------------------

WALLTIME="06:00:00"
MEMORY="80G" # GiB
CPUS="4"

# ----------------------------------------------------------------------------

SCRIPT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
REPO_DIR=$(cd "$SCRIPT_DIR/.." && pwd)
PYTHON="$REPO_DIR/.venv/bin/python"

OUTPUT_ROOT="$(cd "$REPO_DIR" && "$PYTHON" -c \
'from uproot_plots.run_histograms import OUTPUT_ROOT; print(OUTPUT_ROOT)')"

JOB_ID=$(basename "$OUTPUT_ROOT")
LOG_DIR="$OUTPUT_ROOT/logs"

mkdir -p "$LOG_DIR"

# Slurm expands %x and %j to the job name and job ID, respectively.
sbatch \
    --job-name="histograms_$JOB_ID" \
    --output="$LOG_DIR/%x_%j.out" \
    --error="$LOG_DIR/%x_%j.err" \
    --time="$WALLTIME" \
    --cpus-per-task="$CPUS" \
    --mem="$MEMORY" \
    --chdir="$REPO_DIR" \
    --wrap="\"$PYTHON\" \"$SCRIPT_DIR/run_histograms.py\""
