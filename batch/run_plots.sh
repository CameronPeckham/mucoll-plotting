#!/bin/bash
#SBATCH --job-name=plots_WW
#SBATCH --output=logs/plots_%j.out
#SBATCH --error=logs/plots_%j.err
#SBATCH --time=02:00:00
#SBATCH --mem=8G

source .venv/bin/activate
python run_plots.py --config configs/analysis_oscar.yaml