#!/usr/bin/env bash
# Submit the production-comparison runner when the real plots are requested.
set -euo pipefail

WALLTIME="05:00:00"
MEMORY="100G"
CPUS="1"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1

SCRIPT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
REPO_DIR=$(cd "$SCRIPT_DIR/.." && pwd)
PYTHON="$REPO_DIR/.venv/bin/python"
OUTPUT_ROOT="$(cd "$REPO_DIR" && "$PYTHON" -c \
'from uproot_plots.run_event_shape_comparisons import comparison_configs, parse_args; args = parse_args(); print(comparison_configs(args.compare_production, disable_energy_cuts=args.disable_energy_cuts)[0]["output_dir"].parent)' "$@")"
LOG_DIR="$OUTPUT_ROOT/logs"
mkdir -p "$LOG_DIR"
printf -v RUN_COMMAND '%q ' "$PYTHON" "$SCRIPT_DIR/run_event_shape_comparisons.py" "$@"

sbatch \
    --job-name="pythia_event_shapes" \
    --output="$LOG_DIR/%x_%j.out" \
    --error="$LOG_DIR/%x_%j.err" \
    --time="$WALLTIME" \
    --cpus-per-task="$CPUS" \
    --mem="$MEMORY" \
    --chdir="$REPO_DIR" \
    --wrap="$RUN_COMMAND"
