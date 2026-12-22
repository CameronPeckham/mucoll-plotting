#!/usr/bin/env bash
# Submit the figures selected in pyhepmc_plots/config.py to Slurm.
set -euo pipefail

WALLTIME="01:00:00"
MEMORY="50G"

SCRIPT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
REPO_DIR=$(cd "$SCRIPT_DIR/.." && pwd)
PYTHON="$REPO_DIR/.venv/bin/python"

CPUS="$(cd "$REPO_DIR" && "$PYTHON" -c \
'from pyhepmc_plots.config import CONFIG; print(CONFIG["cpus"])')"
OUTPUT_DIR="$(cd "$REPO_DIR" && "$PYTHON" -c \
'from pathlib import Path; from pyhepmc_plots.config import CONFIG; print(Path(CONFIG["output_dir"]).resolve())')"
LOG_DIR="$OUTPUT_DIR/logs"
mkdir -p "$LOG_DIR"

export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export MPLCONFIGDIR="${TMPDIR:-/tmp}/mucoll-pyhepmc-matplotlib-${USER}"
printf -v RUN_COMMAND '%q ' "$PYTHON" -u "$SCRIPT_DIR/run.py"

sbatch --parsable \
    --job-name="pyhepmc_plots" \
    --output="$LOG_DIR/%x_%j.out" \
    --error="$LOG_DIR/%x_%j.err" \
    --time="$WALLTIME" \
    --cpus-per-task="$CPUS" \
    --mem="$MEMORY" \
    --chdir="$REPO_DIR" \
    --wrap="$RUN_COMMAND"
