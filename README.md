# MuColl Plotting

This repository generates 1D histograms from EDM4hep ROOT files using `uproot`, `awkward`, `numpy`, and `matplotlib`.

The plotting entrypoint is `run_plots.py`, which reads a YAML config file and produces PDF and PNG plots for the requested observables.

## What The Code Does

The plotting flow is:

1. `run_plots.py` reads a YAML config passed with `--config`.
2. The config selects one or more plot definitions under `plots:`.
3. Each plot definition chooses:
   - a workflow
   - one or two selectors
   - an observable
   - optional settings such as `title`, `filename`, `bins`, and `yscale`
4. The selector loads arrays from the input ROOT file or ROOT-file directory.
5. The observable computes the quantity to histogram.
6. A plotting workflow builds the histogram and saves:
   - `output_dir/pdf/<filename>.pdf`
   - `output_dir/png/<filename>.png`

## Input Handling

`input_file` can point to either:

- a single ROOT file
- a directory containing many ROOT files named like `reco_output_0.edm4hep.root`, `reco_output_1.edm4hep.root`, ...

If a directory is given, the code scans for `reco_output_*.edm4hep.root`, sorts files by the numeric index in the filename, loads each file, and concatenates the event arrays before plotting.

This is handled in `plotting/selectors/_root_loading.py`.

## Plot Types

The code supports three workflow names in YAML:

### `object_distribution`

Use this when you want one entry per object.

Examples:

- PFO `phi`
- track `theta`
- cluster `phi`

Behavior:

- calls one selector
- computes all object values across all events
- plots a histogram with y-axis label set to the object label, such as `PFOs` or `Tracks`

### `event_distribution`

Use this when you want one entry per event.

Examples:

- multiplicity
- thrust
- sphericity

Behavior:

- calls one selector
- computes one value per event
- plots a histogram with y-axis label `Events`

### `compare_event_distribution`

Use this when you want to overlay two event-level distributions on the same axes.

Examples:

- PFO thrust vs MCParticle thrust
- PFO sphericity vs MCParticle sphericity

Behavior:

- calls two selectors
- computes the same observable for each selector
- draws both histograms as line overlays
- adds a legend

## Selectors

Selectors define which objects are read from the ROOT files.

### `pfo`

Label: `PFOs`

Supports:

- momentum-based observables: `phi`, `theta`
- event-level observables requiring momenta: `thrust`, `transverse_thrust`, `thrust_minor`, `sphericity`, `aplanarity`, `transverse_sphericity`, `c_parameter`, `d_parameter`
- `multiplicity`

Reads from `PandoraPFOs`.

Optional selector config:

- `theta_min`: minimum polar angle in degrees
- `theta_max`: maximum polar angle in degrees

These cuts are applied before computing the observable.

Example:

```yaml
selector: pfo
selector_config:
  theta_min: 15
  theta_max: 165
```

### `mcparticle_final_state`

Label: `MCParticles`

Supports:

- momentum-based observables: `phi`, `theta`
- event-shape observables: `thrust`, `transverse_thrust`, `thrust_minor`, `sphericity`, `aplanarity`, `transverse_sphericity`, `c_parameter`, `d_parameter`
- `multiplicity`

Reads only final-state MC particles with `generatorStatus == 1`.

Optional selector config:

- `theta_min`: minimum polar angle in degrees
- `theta_max`: maximum polar angle in degrees

These cuts are applied before computing the observable.

Example:

```yaml
selector: mcparticle_final_state
selector_config:
  theta_min: 15
  theta_max: 165
```

### `cluster`

Label: `Clusters`

Supports:

- `phi`
- `theta`
- `multiplicity`

Reads from `PandoraClusters`.

### `track`

Label: `Tracks`

Supports:

- `phi`
- `theta`
- `multiplicity`

Reads from `AllTracks` and the associated track-state branches.

## Observables

The following observable names are supported in YAML.

### Object-level observables

- `phi`: azimuthal angle in degrees, default bins `[-180, 180]`
- `theta`: polar angle in degrees, default bins `[0, 180]`

These work for any selector that can provide either direct angle branches or momentum components.

### Event-level observables

- `multiplicity`: number of selected objects per event
- `thrust`: plots `1 - T`
- `transverse_thrust`: plots `1 - T_perp`
- `thrust_minor`: plots `T_m`
- `sphericity`: plots `S`
- `aplanarity`: plots `A`
- `transverse_sphericity`: plots `S_perp`
- `c_parameter`: plots `C`
- `d_parameter`: plots `D`

All event-shape observables require a selector that provides per-object momentum.

## YAML Reference

Each config file has three required top-level fields and a list of plot definitions.

### Top-level fields

#### `input_file`

Required.

Path to either:

- one ROOT file
- one directory containing `reco_output_*.edm4hep.root`

Examples:

```yaml
input_file: /path/to/reco_output_0.edm4hep.root
```

```yaml
input_file: /users/ccpeckha/data/mucoll/ccpeckha/jobs/WW_1k/reco
```

#### `output_dir`

Required.

Directory where plots are written. The code creates `pdf/` and `png/` subdirectories inside it.

Example:

```yaml
output_dir: /path/to/plots
```

#### `job_id`

Required.

A short tag used in default filenames.

Example:

```yaml
job_id: WW_1k
```

### `plots`

Required.

A YAML list. Each item describes one plot.

Example:

```yaml
plots:
  - name: object_distribution
    selector: pfo
    observable: phi
```

## Plot Configuration Fields

The allowed fields depend on the workflow `name`.

### Fields common to many plots

#### `name`

Required.

One of:

- `object_distribution`
- `event_distribution`
- `compare_event_distribution`

#### `observable`

Required.

One of:

- `phi`
- `theta`
- `multiplicity`
- `thrust`
- `transverse_thrust`
- `thrust_minor`
- `sphericity`
- `aplanarity`
- `transverse_sphericity`
- `c_parameter`
- `d_parameter`

#### `title`

Optional.

Custom plot title. If omitted, the workflow builds a default title.

#### `filename`

Optional.

Custom output filename without extension. If omitted, the code creates a default from selector, observable, and `job_id`.

#### `bins`

Optional.

Overrides the default histogram bins.

This should be a YAML list of bin edges.

Example:

```yaml
bins: [0, 10, 20, 30, 40, 50]
```

If omitted, the observable chooses default bins.

#### `yscale`

Optional.

Currently passed directly to Matplotlib `ax.set_yscale(...)`.

Common values:

- `log`
- `linear`

This is used by `event_distribution` and `compare_event_distribution`.

## Workflow-Specific YAML Fields

### `object_distribution`

Required fields:

- `name`
- `selector`
- `observable`

Optional fields:

- `selector_config`
- `title`
- `filename`
- `bins`

Example:

```yaml
- name: object_distribution
  selector: pfo
  observable: theta
```

### `event_distribution`

Required fields:

- `name`
- `selector`
- `observable`

Optional fields:

- `selector_config`
- `title`
- `filename`
- `bins`
- `yscale`

Example:

```yaml
- name: event_distribution
  selector: pfo
  observable: multiplicity
```

### `compare_event_distribution`

Required fields:

- `name`
- `selector_a`
- `selector_b`
- `observable`

Optional fields:

- `selector_a_config`
- `selector_b_config`
- `title`
- `filename`
- `bins`
- `yscale`
- `label_a`
- `label_b`

Example:

```yaml
- name: compare_event_distribution
  selector_a: pfo
  selector_b: mcparticle_final_state
  selector_b_config:
    theta_min: 15
    theta_max: 165
  observable: thrust
  yscale: log
  title: PFO vs MCParticle Thrust
  label_a: Reco PFO
  label_b: Truth MCParticle
```

## Selector Config Reference

### `pfo`

Supported selector config fields:

- `theta_min`: minimum accepted theta in degrees
- `theta_max`: maximum accepted theta in degrees

These are optional. If you omit both, all PFOs are used.

### `cluster`

No selector-specific YAML fields.

### `track`

No selector-specific YAML fields.

### `mcparticle_final_state`

Supported selector config fields:

- `theta_min`: minimum accepted theta in degrees
- `theta_max`: maximum accepted theta in degrees

These are optional. If you omit both, all final-state MC particles are used.

## Default Filenames

If you do not specify `filename`, the defaults are:

- `object_distribution`: `<selector>_<observable>_<job_id>`
- `event_distribution`: `<selector>_<observable>_<job_id>`
- `compare_event_distribution`: `<selector_a>_vs_<selector_b>_<observable>_<job_id>`

Examples:

- `pfo_phi_WW_1k`
- `mcparticle_theta_T1003`
- `pfo_vs_mcparticle_thrust_WW_1k`

Note: the internal selector name for `mcparticle_final_state` is stored as `mcparticle`, so generated filenames and console messages may use `mcparticle` rather than the full YAML selector key.

## Running The Code

Install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Run plots:

```bash
python3 run_plots.py --config configs/analysis_local.yaml
```

Or:

```bash
python3 run_plots.py --config configs/analysis_oscar.yaml
```

## Example Config

```yaml
input_file: /users/ccpeckha/data/mucoll/ccpeckha/jobs/WW_1k/reco
output_dir: /users/ccpeckha/data/mucoll/ccpeckha/plots/WW_1k
job_id: WW_1k

plots:
  - name: event_distribution
    selector: pfo
    observable: multiplicity

  - name: object_distribution
    selector: pfo
    observable: phi

  - name: object_distribution
    selector: mcparticle_final_state
    selector_config:
      theta_min: 15
      theta_max: 165
    observable: theta

  - name: compare_event_distribution
    selector_a: pfo
    selector_b: mcparticle_final_state
    selector_b_config:
      theta_min: 15
      theta_max: 165
    observable: thrust
    yscale: log
    label_a: Reco PFO
    label_b: Truth MCParticle
```

## Notes And Limitations

- `phi` and `theta` are plotted in degrees.
- `pfo` theta cuts are configured in degrees.
- `mcparticle_final_state` theta cuts are configured in degrees.
- `compare_event_distribution` is intended for event-level observables. It can technically be used with object-level observables, but the y-axis label will still be `Events`, so event-level quantities are the cleanest use.
- Default bins are hard-coded in the observable classes unless you override them with `bins`.
- The plotting code currently makes simple 1D histograms only.
