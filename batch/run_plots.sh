#!/bin/bash
#SBATCH --job-name=plots_WW
#SBATCH --output=/users/ccpeckha/data/mucoll/ccpeckha/logs/plots_%j.out
#SBATCH --error=/users/ccpeckha/data/mucoll/ccpeckha/logs/plots_%j.err
#SBATCH --time=02:00:00
#SBATCH --mem=8G

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

source "${REPO_ROOT}/.venv/bin/activate"
python "${REPO_ROOT}/run_plots.py" --config "${REPO_ROOT}/configs/analysis_oscar.yaml"
