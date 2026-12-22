"""Plot and time isotropy for PROD-021 and PROD-023 independently.

Run both with ``python -m pyhepmc_plots.plot.isotropy``, or use
``--production PROD-021`` (or PROD-023) to run one production per batch job.
Input files, labels, cuts, and the default output directory come from CONFIG.
Each production writes its own PNG and timing JSON, so separate jobs can share
the output directory.
"""

import argparse
import json
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
from mucoll_event_shapes import (
    compute_spherical_isotropy,
    sphere_reference,
)

# Support direct execution as well as python -m from the repository root.
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from pyhepmc_plots.common import (
    reader,
    apply_cuts,
    build_histograms,
    plot_sample_histogram_grid
)


PRODUCTIONS = ("PROD-021", "PROD-023")

HISTOGRAM_SPECS = {
    "one_minus_isotropy": {
        "type": "event_shape",
        "field": "one_minus_isotropy",
        # I_sph above 1 gives negative values; retain the existing raw range.
        "bins": np.linspace(-0.1, 1.0, 51),
        "title": "One Minus Spherical Isotropy",
        "xlabel": r"$1 - I_{\mathrm{sph}}$",
        "ylabel": "Probability density",
        "yscale": "log"
    }
}


def collect_histograms(input_file, cuts):
    histograms = build_histograms(HISTOGRAM_SPECS)
    isotropy_reference = sphere_reference(nval=2)

    for particles in reader(input_file):
        selected = apply_cuts(particles, cuts)
        if selected is None:
            continue

        momenta = np.column_stack((selected["px"], selected["py"], selected["pz"]))
        # Measure in the supplied frame, adding a massless recoil particle.
        isotropy = compute_spherical_isotropy(
            momenta, energies=selected["energy"], reference=isotropy_reference,
            recoil=True,
        )
        if not np.isfinite(isotropy):
            continue

        histograms["one_minus_isotropy"] += np.histogram(1.0 - isotropy, HISTOGRAM_SPECS["one_minus_isotropy"]["bins"])[0]

    # Normalize each observable over its own valid, in-range entries.
    for name, counts in histograms.items():
        density = counts.astype(float)
        total = counts.sum()
        if total:
            density /= total * np.diff(HISTOGRAM_SPECS[name]["bins"])
        histograms[name] = density

    return histograms


def run(samples, output_dir, cuts):
    """Write one isotropy figure and wall-clock timing record per production."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    for sample in samples:
        production = next(
            part for part in Path(sample["input_file"]).parts if part in PRODUCTIONS
        )
        print(f"Starting isotropy for {production}: {sample['input_file']}", flush=True)
        started = perf_counter()
        histograms = collect_histograms(sample["input_file"], cuts)
        histogram_seconds = perf_counter() - started

        filename = f"isotropy_{production}"
        plot_sample_histogram_grid(
            sample_histograms=[(f"{production} ({sample['label']})", histograms)],
            specs=HISTOGRAM_SPECS,
            names=["one_minus_isotropy"],
            output_dir=output_dir,
            filename=filename,
            num_cols=1,
        )
        elapsed_seconds = perf_counter() - started
        timing = {
            "production": production,
            "label": sample["label"],
            "input_file": str(sample["input_file"]),
            "cuts": cuts,
            "histogram_seconds": histogram_seconds,
            "elapsed_seconds": elapsed_seconds,
        }
        timing_path = output_dir / f"{filename}_timing.json"
        timing_path.write_text(json.dumps(timing, indent=2) + "\n")
        print(
            f"{production}: histogram collection {histogram_seconds:.3f} s; "
            f"total including plotting {elapsed_seconds:.3f} s "
            f"({elapsed_seconds / 60:.2f} min). Timing saved to {timing_path}",
            flush=True,
        )


def main():
    from pyhepmc_plots.config import CONFIG

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--production", nargs="+", choices=PRODUCTIONS, default=list(PRODUCTIONS),
        help="Production(s) to process; defaults to both. Select one per batch job.",
    )
    parser.add_argument(
        "--output-dir", type=Path, default=Path(CONFIG["output_dir"]),
        help="Directory for production-specific plots and timing JSON files.",
    )
    args = parser.parse_args()

    samples = []
    for production in dict.fromkeys(args.production):
        matches = [
            sample for sample in CONFIG["samples"]
            if production in Path(sample["input_file"]).parts
        ]
        if len(matches) != 1:
            parser.error(f"Expected exactly one configured sample for {production}; found {len(matches)}")
        samples.extend(matches)

    started = perf_counter()
    run(samples=samples, output_dir=args.output_dir, cuts=CONFIG["cuts"])
    print(f"Isotropy job completed in {perf_counter() - started:.3f} s", flush=True)


if __name__ == "__main__":
    main()
