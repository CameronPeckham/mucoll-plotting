#!/bin/bash
#SBATCH --job-name=plots_WW
#SBATCH --output=/users/ccpeckha/data/mucoll/ccpeckha/logs/plots_%j.out
#SBATCH --error=/users/ccpeckha/data/mucoll/ccpeckha/logs/plots_%j.err
#SBATCH --time=12:00:00
#SBATCH --cpus-per-task=8
#SBATCH --mem=96G

cd /users/ccpeckha/work/bib/mucoll-plotting || exit 1

/users/ccpeckha/work/bib/mucoll-plotting/.venv/bin/python run_plots.py --config configs/analysis_endcap.yaml
/users/ccpeckha/work/bib/mucoll-plotting/.venv/bin/python run_plots.py --config configs/analysis_barrel.yaml