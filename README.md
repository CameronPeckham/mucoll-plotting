# Muon Collider Plotting

`mucoll-plotting` streams reconstructed muon-collider events from EDM4hep ROOT
files and produces comparison plots for Monte Carlo particles, tracks, calorimeter
clusters, and particle-flow objects (PFOs). It uses Uproot and Awkward Array so
large samples can be processed in bounded-size batches instead of loaded entirely
into memory.

## Workflows

Two workflows are available:

- `overlay` compares MC particles, tracks, clusters, and PFOs. It plots object
  multiplicity, angles, energy and transverse momentum, plus thrust and
  sphericity-tensor event shapes.
- `track_analysis` plots track holes, hits, degrees of freedom, chi-squared, and
  reduced chi-squared.

The `overlay` workflow treats stable MC particles as generator status 1, can
remove all neutrino flavors, treats clusters as massless objects pointing from
the origin, and uses a massless approximation for track four-momenta.

## Setup

From this directory, create a virtual environment and install the pinned
dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

The input directory must contain one or more `.root` files with an `events` tree
and the EDM4hep collection/branch names used by the readers in
`plotting/readers/`.

## Run locally

Run every workflow listed in a configuration:

```bash
python run_plots.py --config configs/barrel.yaml
```

Override that list with one or more `--workflow` options:

```bash
python run_plots.py \
  --config configs/barrel.yaml \
  --workflow overlay \
  --workflow track_analysis
```

Workflow names are executed in the order supplied. An unknown name causes the
program to stop with an error.

## Configuration

Configuration files are YAML. The checked-in files under `configs/` are concrete
examples for barrel and barrel-plus-endcap acceptance. A minimal complete
configuration looks like this:

```yaml
input_dir: /path/to/reconstructed/root/files
output_dir: /path/to/plots

job_id: sample_name
step_size: 10 MB

min_theta: 10
max_theta: 170
min_obj_energy: null
min_event_energy: null

neutrino_cut: true

track_state_location: interaction_point
track_max_holes: null
track_max_reduced_chi2: null
track_min_hits: null

workflows:
  - overlay
  - track_analysis
```

The fields have the following meanings:

| Field | Meaning |
| --- | --- |
| `input_dir` | Directory searched as `*.root`; each file must contain an `events` tree. |
| `output_dir` | Directory where PNG plots are written; it is created if needed. |
| `job_id` | Suffix added to every output filename. |
| `step_size` | Uproot batch size, such as `10 MB`. This bounds memory per reader batch. |
| `min_theta`, `max_theta` | Strict polar-angle acceptance bounds in degrees. |
| `min_obj_energy` | Strict per-object energy threshold in GeV, or `null` to disable it. |
| `min_event_energy` | Strict total selected-object energy threshold in GeV, or `null` to disable it. |
| `neutrino_cut` | If true, remove MC particles with absolute PDG ID 12, 14, or 16. |
| `track_state_location` | Track state used for kinematics: `interaction_point` or `first_hit`. |
| `track_max_holes` | Strict upper bound on track holes, or `null`. |
| `track_max_reduced_chi2` | Strict upper bound on track chi-squared/NDF, or `null`. |
| `track_min_hits` | Strict lower bound on tracker hits, or `null`. |
| `workflows` | Ordered list containing `overlay`, `track_analysis`, or both. |

Object cuts are applied first. If `min_event_energy` is enabled, event energy is
then computed from only the objects that survived those cuts.

## Outputs

Depending on the selected workflows, the output directory receives:

- `event_shape_distributions_<job_id>.png`
- `energy_distributions_<job_id>.png`
- `angle_distributions_<job_id>.png`
- `multiplicity_<job_id>.png`
- `track_quality_distributions_<job_id>.png`

Matplotlib uses its non-interactive `Agg` backend, so plotting works in batch and
headless environments.

## Submit with Slurm

`run_plots.sh` submits one Slurm job for each `configs/*.yaml` file:

```bash
./run_plots.sh
```

Before using it on another system, update the hard-coded `REPO_DIR` and `LOG_DIR`
paths and review the requested time, CPU, and memory resources. Standard output
and error are written to the log directory with the Slurm job name and ID.

## Code organization

```text
run_plots.py                 CLI and workflow dispatch
configs/                     YAML run configurations
plotting/readers/            batched ROOT branch readers
plotting/interpreters/       common kinematics and units
plotting/cuts/               object- and event-level selections
plotting/observables/        thrust and tensor event shapes
plotting/histograms/         histogram specifications and accumulation
plotting/workflows/          end-to-end analysis workflows
plotting/plotters.py         PNG rendering helpers
notebooks/                   exploratory analysis notebooks
```

To add a histogram, define its bins and reduction type in
`plotting/histograms/build.py`, then include its name in the appropriate workflow.
To add a workflow, expose a `run(config)` function and register it in
`WORKFLOW_MAP` in `run_plots.py`.
