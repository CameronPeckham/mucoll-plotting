#!/bin/bash
#SBATCH --job-name=plots_WW
#SBATCH --output=/users/ccpeckha/data/mucoll/ccpeckha/logs/plots_%j.out
#SBATCH --error=/users/ccpeckha/data/mucoll/ccpeckha/logs/plots_%j.err
#SBATCH --time=02:00:00
#SBATCH --mem=8G

if [[ -n "${SLURM_SUBMIT_DIR:-}" ]]; then
    REPO_ROOT="${SLURM_SUBMIT_DIR}"
else
    SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
    REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
fi

cd "${REPO_ROOT}" || exit 1

if [[ ! -x "${REPO_ROOT}/.venv/bin/python" ]]; then
    echo "Missing virtualenv python at ${REPO_ROOT}/.venv/bin/python" >&2
    echo "Submit the job from the repo root on Oscar, or update REPO_ROOT in batch/run_plots.sh." >&2
    exit 1
fi

"${REPO_ROOT}/.venv/bin/python" "${REPO_ROOT}/run_plots.py" --config "${REPO_ROOT}/configs/analysis_oscar.yaml"
