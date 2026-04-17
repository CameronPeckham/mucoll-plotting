#!/bin/bash
#SBATCH --job-name=plots_WW
#SBATCH --output=/users/ccpeckha/data/mucoll/ccpeckha/logs/plots_%j.out
#SBATCH --error=/users/ccpeckha/data/mucoll/ccpeckha/logs/plots_%j.err
#SBATCH --time=04:00:00
#SBATCH --mem=20G

cd /users/ccpeckha/work/bib/mucoll-plotting || exit 1

/users/ccpeckha/work/bib/mucoll-plotting/.venv/bin/python run_plots.py --config configs/analysis_endcap.yaml
/users/ccpeckha/work/bib/mucoll-plotting/.venv/bin/python run_plots.py --config configs/analysis_barrel.yaml