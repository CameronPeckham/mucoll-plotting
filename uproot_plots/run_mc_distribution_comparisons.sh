#!/usr/bin/env bash
# Submit both MC production pairs and all acceptance/cut selections.
set -euo pipefail
SCRIPT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
REPO_DIR=$(cd "$SCRIPT_DIR/.." && pwd)
PYTHON="$REPO_DIR/.venv/bin/python"
LOG_DIR="$REPO_DIR/../mucoll-productions/plots/pythia_mc_distributions/logs"
mkdir -p "$LOG_DIR"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export MPLCONFIGDIR="${TMPDIR:-/tmp}/mucoll-mc-comparison-matplotlib-${USER}"
printf -v RUN_COMMAND '%q ' "$PYTHON" "$SCRIPT_DIR/run_mc_distribution_comparisons.py"
sbatch --parsable --job-name="pythia_mc_distributions" \
    --output="$LOG_DIR/%x_%j.out" --error="$LOG_DIR/%x_%j.err" \
    --time="01:00:00" --cpus-per-task=1 --mem=8G \
    --chdir="$REPO_DIR" --wrap="$RUN_COMMAND"
