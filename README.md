# Muon Collider Plotting

`mucoll-plotting` streams reconstructed muon-collider events from EDM4hep ROOT
files and produces comparison plots for Monte Carlo particles, tracks, calorimeter
clusters, and particle-flow objects (PFOs). It uses Uproot and Awkward Array so
large samples can be processed in bounded-size batches instead of loaded entirely
into memory.

## PYTHIA event-shape production comparisons

`uproot_plots/run_event_shape_comparisons.py` compares PROD-005 and PROD-013 for each
collection. It is separate from the original collection-overlay runner.
The default settings make **two PNGs per angular acceptance**, or four
across the barrel and barrel-plus-endcap configurations:

| Production | PYTHIA setting |
| --- | --- |
| PROD-005 | Tune:ee = 7 |
| PROD-013 | Tune:ee = 2 |

Each comparison group produces one PFO grid and one stable-MC-particle grid.
Each grid contains `1-T`, linearized sphericity, aplanarity, C, and D in the
three-column, two-row arrangement: three histograms on top, two below, and the
shared key in the bottom-right slot. Histograms use solid lines, with colors
identifying the two productions consistently across every figure. Line thickness
uses the same Matplotlib stair default as the overlay workflow. Key entries
show the parameter value before the production ID. Event totals are reported
in the processing log. The figures contain only the histograms and key, with
no ratio panels, error bars, bands, markers, background grid lines, or figure-wide
heading. Individual observable titles remain.

To generate **only a synthetic formatting preview**, without opening any ROOT
files or calculating real event shapes:

```bash
python uproot_plots/run_event_shape_comparisons.py --preview
```

The example is written to
`previews/formatting_preview_event_shapes_pfo_tune_ee_barrel.png` and explicitly
labeled as synthetic. It uses the same rendering code as the production plots.

When ready to process real events, review `INPUT_ROOT`, `OUTPUT_ROOT`,
`PRODUCTIONS`, `PARAMETER_GROUPS`, and `CONFIGS` in the new runner. Then, on a
compute node, run:

```bash
python uproot_plots/run_event_shape_comparisons.py
```

Alternatively, submit the dedicated launcher (review its time/memory settings):

```bash
bash uproot_plots/run_event_shape_comparisons.sh
```

To compare PROD-005 separately with PROD-012 and PROD-013 with both minimum
energy cuts disabled, submit:

```bash
bash uproot_plots/run_event_shape_comparisons.sh --compare-production PROD-012 --disable-energy-cuts
bash uproot_plots/run_event_shape_comparisons.sh --compare-production PROD-013 --disable-energy-cuts
```

These runs write to separate
`pythia_event_shapes/PROD-005_vs_<PROD-012|PROD-013>/no_energy_cuts/`
directories, each containing `barrel`, `barrel-endcap`, and `logs` folders.
Angular, stable-particle, and neutrino selections still apply. The default
invocation retains the 1 GeV object and 10 GeV event energy cuts.

The real runner searches each production's `reco/*.root` directory, checks that
all configured inputs exist before processing, and streams the existing MC/PFO
readers, interpreters, cuts, and event-shape implementations. It computes each
production/collection once per acceptance. Comparison groups list two or three
distinct productions in `series`, each with a `production_id`.
The runner does not write a reusable dataset or
histogram cache.

Default selections match `uproot_plots/run_histograms.py`: 40–140 degrees for barrel,
10–170 degrees for barrel plus endcaps, object energy >= 1 GeV, and summed
selected-object energy >= 10 GeV. MC uses generator status 1 and excludes all
neutrino flavors. The event-energy selection is applied independently to each
collection; PFO and MC plots need not represent identical selected event samples.

Each bin is divided by the number of **valid selected events** for that
observable (finite and inside the histogram range), so the bin contents sum to
one. There is no division by bin width, and the y-axis is labeled
**Normalized count**. Underflow, overflow, and nonfinite values are
excluded from the normalization and reported per observable in the terminal or
batch log. The final bin includes its upper edge. Empty histograms stay zero.
Processed events are all events read from the input files. Selected events are
those remaining after the event-energy cut, evaluated from objects that passed
the angular and object-energy cuts. MC additionally selects stable particles
and can remove neutrinos. Selected counts can differ between collections, and
an undefined or out-of-range shape may still exclude a selected event from an
individual histogram. If the event-energy cut is disabled, all processed events
remain selected, including events with no surviving objects.

Set `yscale` to `log` (default) or `linear`. The binning is inherited from
`uproot_plots/build.py`.

Real outputs are written under
`mucoll-productions/plots/pythia_event_shapes/PROD-005_vs_PROD-013/{barrel,barrel-endcap}/`, named
`event_shapes_<pfo|mc>_tune_ee_<acceptance>.png`.
Slurm logs are written under that output root's `logs/` directory.

Checks use synthetic inputs and can be run without accessing productions:

```bash
python -m unittest discover -s tests -v
```

## Workflows

### MC production distribution overlays

Run `bash uproot_plots/run_mc_distribution_comparisons.sh` to generate separate PROD-005 vs
PROD-012 and PROD-005 vs PROD-013 comparisons of stable visible MC particles
from each production's reconstruction files. Each pair has an eight-panel energy
figure, a two-panel theta/phi figure, and a multiplicity figure bounded to 0–200
(50 bins). Both angular acceptances and both standard energy cuts (particle
energy >= 1 GeV, selected event energy >= 10 GeV) and disabled energy cuts are
included. Generator status 1 and neutrino removal apply throughout.

The output root is `mucoll-productions/plots/pythia_mc_distributions/`, with
`PROD-005_vs_PROD-012` and `PROD-005_vs_PROD-013` directories, each containing
`standard_cuts` and `no_energy_cuts`, then `barrel` and `barrel-endcap`.
Each directory receives `energy_distributions_mc_tune_ee.png`,
`angle_distributions_mc_tune_ee.png`, `multiplicity_mc_tune_ee.png`, and a
`histograms.json` sidecar containing raw counts, bins, selections, event totals,
and excluded-entry accounting. Every displayed histogram is normalized to its
own finite in-range entries without dividing by bin width. The logarithmic
energy panels retain the existing 1 GeV lower bin edge, so softer entries in
the no-energy-cut sample appear only in the linear panels and are counted as
underflow for the logarithmic panels. Multiplicity overflow is recorded in the
sidecar. Each production is read once to fill all four selections; no event
shapes or other collections are computed by this runner.

The original aggregate workflows are:

- `overlay` compares MC particles, tracks, clusters, and PFOs. It plots object
  multiplicity, angles, energy and transverse momentum, plus thrust and
  sphericity-tensor event shapes.
- `track_analysis` plots track holes, hits, degrees of freedom, chi-squared, and
  reduced chi-squared.

Nine BIB diagnostic workflows are also available:

- `exclusive_regions` compares the disjoint +z endcap, barrel, and -z endcap
  regions. It reports per-event means, standard errors, endcap/barrel ratios,
  and outside-acceptance activity. The angular and collection-identity detector
  plots classify the same tracker/selected-calorimeter hit populations.
- `acceptance_scan` scans symmetric minimum-theta (equivalently maximum
  absolute-eta) cuts for tracks, clusters, PFOs, and selected ECAL/HCAL hits.
- `eta_phi_maps` writes separate +z and -z count- and energy-weighted maps for
  tracks, clusters, PFOs, selected ECAL hits, and selected HCAL hits. Both
  hemispheres share color scales.
- `energy_angle` plots energy and transverse activity against theta and eta,
  extending to sub-MeV hit energies, and writes cumulative threshold curves.
- `per_event_distributions` covers the complete finite ranges of multiplicity,
  summed energy, scalar transverse activity, vector transverse imbalance, and
  energy hemisphere asymmetry. Medians, 16--84% intervals, and underflow,
  overflow, and nonfinite counts are shown or recorded.
- `reconstruction_stages` follows ECAL/HCAL detector-cell content from overlay
  SimHits through digitized, reconstructed, selected, cluster-assigned, and
  PFO-assigned hit references, split by collection identity and layer. A
  separate object panel shows actual Pandora cluster and PFO counts and energy.
- `timing_diagnostics` plots the stored TOF-corrected hit-time residual versus
  eta, layer, and energy before selection, after the timing window alone, and
  after the stored combined selector.
- `track_origin_fakes` plots final-track AtIP impact parameters, first-hit
  radius, transverse momentum, hits, holes, and reduced chi-squared versus eta,
  plus the AllTracks-to-DedupedTracks-to-SiTracks collection flow.
- `pandora_associations` plots reconstructed PFO type/charge, track and cluster
  link multiplicities, the charged-PFO cluster/PFO energy ratio, and PFO-linked
  versus unlinked Pandora input SiTracks.

Each diagnostic workflow writes a JSON sidecar covering its PNGs, with exact
totals, definitions, underflow/overflow accounting, and reconciliation values.

The separate event-display runner provides four detector-aware r-z stages:
post-overlay simulated hits, digitized/selected hits, reconstructed tracks and
clusters, and particle-flow objects. See
[`event_displays/README.md`](event_displays/README.md) for collection semantics
and interpretation.

The `overlay` workflow treats stable MC particles as generator status 1, can
remove all neutrino flavors, treats clusters as massless objects pointing from
the origin, and uses a massless approximation for track four-momenta.

### Event-shape code attribution

The thrust implementation is adapted from the
[Rivet 1.1.3 `Thrust` implementation](https://rivet.hepforge.org/code/1.1.3/a00120.html),
authored by **Andy Buckley**. That source also credits **Stefan Gieseke's**
Herwig++ recoding of the HERWIG `tasso` code as the basis of the Rivet
implementation.

The linearized 3D sphericity tensor and the aplanarity, C-parameter, and
D-parameter calculations are adapted from the Rivet analysis
[`ATLAS_2020_I1808726`](https://heprivet.org/analyses/ATLAS_2020_I1808726/),
authored by **Javier Llorente** and **Deepak Kar**.

## Setup

From this directory, create a virtual environment and install the pinned
dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

The input directory must contain one or more reconstruction `.root` files with
an `events` tree and the EDM4hep collections used by the readers under
`uproot_plots/readers/`. These files can be produced with the MuonColliderSoft
`mucoll-benchmarks` chain driven by
[`mucoll-slurm`](https://github.com/leblanc-lab/mucoll-slurm).

The aggregate readers search the configured directory as `*.root`, while the
diagnostic pattern is configurable; neither searches subdirectories
recursively. If reconstruction files remain in separate
`job_N/` directories after production, collect or link them into one input
directory before plotting.

Edit the Oscar and laptop path blocks near the top of `uproot_plots/run_histograms.py`. The script
uses the Oscar paths when `OSCAR_DATA_DIR` exists and otherwise uses the laptop
paths.

## Run interactively

Run all configurations in `CONFIGS`:

```bash
python uproot_plots/run_histograms.py
```

Run the events and stages selected in `RZ_STAGES_CONFIG` with:

```bash
python run_event_displays.py
```

On Oscar, first request an interactive worker node; do not run a full plotting
job on a login node. If `mucoll-slurm` is checked out beside this repository,
its interactive helper can be used:

```bash
source ../mucoll-slurm/scripts/interact.sh
python uproot_plots/run_histograms.py
```

The current script runs the barrel configuration, the barrel-plus-endcap
configuration, and then `DIAGNOSTIC_CONFIG`. The diagnostic pass reads the full
sample once per selected workflow and is intended for a compute node. Each
configuration runs its workflows in the listed order. Interactive output is
written to the terminal; log files are created only for Slurm batch jobs.

## Configuration

Configuration lives directly in `uproot_plots/run_histograms.py`, following the same basic pattern
as the `mucoll-slurm` submitters: edit a small settings section, then run the
script without command-line configuration arguments.

`COMMON_CONFIG` contains settings shared by every angular acceptance.
`BARREL_CONFIG` and `BARREL_ENDCAP_CONFIG` configure the original aggregate
plots. `DIAGNOSTIC_CONFIG` runs the BIB diagnostics once because those
workflows define their own scans and region boundaries:

```python
BARREL_CONFIG = {
    **COMMON_CONFIG,
    "output_dir": str(OUTPUT_ROOT / "barrel"),
    "job_id": "bib_full_B",
    "min_theta": 40,
    "max_theta": 140,
}

BARREL_ENDCAP_CONFIG = {
    **COMMON_CONFIG,
    "output_dir": str(OUTPUT_ROOT / "barrel-endcap"),
    "job_id": "bib_full_BE",
    "min_theta": 10,
    "max_theta": 170,
}

DIAGNOSTIC_CONFIG = {
    **COMMON_CONFIG,
    "output_dir": str(OUTPUT_ROOT / "diagnostics"),
    "input_pattern": "reco_output_*.edm4hep.root",
    "diagnostic_max_files": None,
    "workflows": [
        "exclusive_regions",
        "acceptance_scan",
        # ...the remaining diagnostic workflows...
    ],
}
```

Set `diagnostic_max_files` to `1` or another small value for a quick check. A
value of `None` processes every matching file. The default disjoint angular
regions are 10 <= theta < 40 degrees (+z endcap), 40 <= theta <= 140 degrees
(barrel), and 140 < theta <= 170 degrees (-z endcap); activity outside 10--170
degrees is reported rather than silently discarded.

`CONFIGS` determines which configurations run and their order. Remove an entry
to disable it or append another configuration to add a new acceptance.

The configuration fields have the following meanings:

| Field | Meaning |
| --- | --- |
| `input_dir` | Directory searched as `*.root`; each file must contain an `events` tree. |
| `output_dir` | Directory where PNG plots are written; it is created if needed. |
| `job_id` | Suffix added to every output filename. |
| `step_size` | Uproot batch size, such as `10 MB`. This bounds memory per reader batch. |
| `min_theta`, `max_theta` | Inclusive polar-angle acceptance bounds in degrees. |
| `min_obj_energy` | Inclusive minimum per-object energy in GeV, or `None` to disable it. |
| `min_event_energy` | Inclusive minimum total selected-object energy in GeV, or `None` to disable it. |
| `neutrino_cut` | If `True`, remove MC particles with absolute PDG ID 12, 14, or 16. |
| `track_state_location` | Track state used for kinematics: `interaction_point` or `first_hit`. |
| `track_max_holes` | Inclusive maximum number of track holes, or `None`. |
| `track_max_reduced_chi2` | Inclusive maximum track chi-squared/NDF, or `None`. |
| `track_min_hits` | Inclusive minimum number of tracker hits, or `None`. |
| `input_pattern` | Optional filename pattern; diagnostics use `reco_output_*.edm4hep.root`. |
| `diagnostic_max_files` | Optional maximum number of sorted files used by diagnostics. |
| `region_*_theta_deg` | Outer-acceptance and barrel/endcap boundaries for disjoint-region plots. |
| `workflows` | Ordered list of registered aggregate or diagnostic workflow names. |

Object cuts are applied first. If `min_event_energy` is enabled, event energy is
then computed from only the objects that survived those cuts.

## Outputs

The default run produces this layout:

```text
OUTPUT_ROOT/
├── barrel/
├── barrel-endcap/
├── diagnostics/
└── logs/                 # Slurm batch logs only
```

Depending on the selected aggregate workflows, each acceptance directory receives:

- `event_shape_distributions_<job_id>.png`
- `energy_distributions_<job_id>.png`
- `angle_distributions_<job_id>.png`
- `multiplicity_<job_id>.png`
- `track_quality_distributions_<job_id>.png`

Diagnostic outputs are grouped by workflow beneath `OUTPUT_ROOT/diagnostics/`.
For example, timing PNGs and `timing_diagnostics.json` are written beneath
`diagnostics/timing_diagnostics/`.

### Scientific interpretation notes

- Diagnostic region totals are divided by the total number of processed
  events, including events with zero entries. They are not independently
  unit-area normalized.
- Calorimeter `Rec.time` is already the digitizer's propagation-corrected
  earliest-contribution residual. Do not subtract time of flight again. The
  stored selected subsets combine the -0.3 to 0.3 ns window with configured
  energy thresholds, so selected/preselection is not a pure timing efficiency.
- Overlay calorimeter contribution collections were not retained in these
  reconstruction files, so a pre-digitizer SimHit timing comparison cannot be
  recovered from this production.
- SimHit deposited energy and calibrated Rec shower energy are different stage
  quantities. The reconstruction-stage workflow displays both but does not
  interpret their ratio as an efficiency; digitized response is deliberately
  not labeled in GeV.
- Cluster/PFO detector energy is apportioned using linked raw Rec-hit energy
  fractions. Object counts use the dominant constituent category and mixed
  objects are reported explicitly.
- `bib_full` has empty `SiTrackRelations` because overlay MC particles were not
  merged. Truth purity and fake rate are therefore reported as unavailable,
  not as 0% purity or 100% fake. A PFO-unlinked SiTrack is likewise not assigned
  a reconstruction rejection reason.

Matplotlib uses its non-interactive `Agg` backend, so plotting works in batch and
headless environments.

## Submit with Slurm

`uproot_plots/run_histograms.sh` submits one Slurm job that runs every configuration in `CONFIGS`
sequentially:

```bash
./uproot_plots/run_histograms.sh
```

The launcher locates the repository automatically, reads `OUTPUT_ROOT` from
`uproot_plots/run_histograms.py`, creates `OUTPUT_ROOT/logs`, and uses the basename of
`OUTPUT_ROOT` in the Slurm job name. Standard output and error are written as:

```text
OUTPUT_ROOT/logs/histograms_<study>_<slurm-job-id>.out
OUTPUT_ROOT/logs/histograms_<study>_<slurm-job-id>.err
```

Review `WALLTIME`, `MEMORY`, and `CPUS` near the top of `uproot_plots/run_histograms.sh` before
submitting. The Slurm memory value must include its unit; for example, request
80 GiB with `MEMORY="80G"`.

## Code organization

```text
uproot_plots/                ROOT/Uproot histogram framework and launchers
├── run_histograms.py        histogram paths, configurations, and dispatch
├── run_histograms.sh        Oscar histogram submission and batch logs
├── run_event_shape_comparisons.py
├── run_event_shape_comparisons.sh
├── run_mc_distribution_comparisons.py
├── run_mc_distribution_comparisons.sh
├── readers/                 batched ROOT branch readers
├── interpreters/            common kinematics and units
├── cuts/                    object- and event-level selections
├── observables/             thrust and tensor event shapes
├── workflows/               end-to-end histogram workflows
├── build.py                 histogram specifications and allocation
├── update.py                histogram accumulation
└── plotters.py              PNG rendering helpers
pyhepmc_plots/               generator-level HepMC figures
├── config.py                input/output paths, cuts, and requested figures
├── run.py                   figure dispatch
├── run.sh                   Slurm submission and batch logs
├── common.py                event reading, cuts, and histogram helpers
└── plot/                    individual figure modules
notebooks/                   exploratory analysis notebooks
```

Run the commands above from the `mucoll-plotting` directory. The HepMC driver
is `python pyhepmc_plots/run.py`; the drivers also support module execution,
for example `python -m uproot_plots.run_histograms` and
`python -m pyhepmc_plots.run`.

Submit the HepMC figures with `bash pyhepmc_plots/run.sh`. Set `cpus` in
`pyhepmc_plots/config.py` for both the Slurm CPU request and the worker count
used by `event_shapes_parallel`. Adjust `WALLTIME` and `MEMORY` in the shell
script as needed. Logs are written under the configured `output_dir` in
`logs/pyhepmc_plots_<job-id>.out` and `.err`. The parallel event-shape module
uses `sphere_reference(nval=4)` and writes only
`event_shape_distributions_parallel.png`.

HepMC normalization is defined in each module under `pyhepmc_plots/plot/`.
Object energy, transverse momentum, and angular distributions are divided by
the number of processed events (before the event-energy cut) and by bin width.
Their integrals give the selected, in-range particle yield per processed event.
Multiplicity, event energy, scalar event transverse momentum, and event-shape
distributions have unit area over their valid, in-range entries, with bin-width
division. Empty histograms remain zero. The shared plotters draw these values
directly; there is no normalization switch in `config.py`.

The HepMC event-shape grid also includes one minus spherical isotropy,
`1 - I_sph`, computed with
`mucoll-event-shapes[isotropy]` (which requires POT). It uses selected particle
energies as weights and a shared `sphere_reference(nval=2)` (192 points),
in the supplied lab frame with a massless recoil particle. Higher `1 - I_sph`
means more isotropic: an equal back-to-back pair is near 0 and a uniform sphere
is near 1. Its histogram covers -0.1–1, retaining small negative values from
reference discretization or massive energy weighting without clipping. The
histogram key is `one_minus_isotropy`; the underlying calculation still returns
raw `I_sph`. Like the other shapes, the histogram is normalized over its own
valid, in-range entries.

To add a histogram, define its bins and reduction type in
`uproot_plots/build.py`, then include its name in the appropriate workflow.
To add a workflow, expose a `run(config)` function and register it in
`WORKFLOW_MAP` in `uproot_plots/run_histograms.py` or `run_event_displays.py`.
