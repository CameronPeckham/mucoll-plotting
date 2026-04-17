#!/bin/bash
#SBATCH --job-name=plots_WW
#SBATCH --output=/users/ccpeckha/data/mucoll/ccpeckha/logs/plots_%j.out
#SBATCH --error=/users/ccpeckha/data/mucoll/ccpeckha/logs/plots_%j.err
#SBATCH --time=04:00:00
#SBATCH --mem=20G

cd "$(dirname "$0")/.." || exit 1
./.venv/bin/python run_plots.py --config configs/analysis_endcap.yaml
