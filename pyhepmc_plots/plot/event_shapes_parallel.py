"""Produce the event-shape figure with parallel nval=4 isotropy."""

from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from functools import partial
from multiprocessing import get_context

import numpy as np
from mucoll_event_shapes import (
    compute_spherical_isotropy,
    compute_thrust_and_axis,
    compute_tensor_event_shapes,
    sphere_reference,
)
from pyhepmc_plots.common import (
    reader,
    apply_cuts,
    build_histograms,
    collect_samples,
    plot_sample_histogram_grid,
)
from pyhepmc_plots.plot.event_shapes import HISTOGRAM_SPECS


_BATCH_SIZE = 32
_WORKER_REFERENCE = None


def _initialize_worker():
    global _WORKER_REFERENCE
    _WORKER_REFERENCE = sphere_reference(nval=4)


def _process_batch(events):
    """Return raw histogram counts for one batch."""
    histograms = build_histograms(HISTOGRAM_SPECS)

    for momenta, energies in events:
        thrust, _ = compute_thrust_and_axis(momenta)
        tensor_shapes = compute_tensor_event_shapes(momenta)
        if tensor_shapes is None:
            continue

        isotropy = compute_spherical_isotropy(
            momenta,
            energies=energies,
            reference=_WORKER_REFERENCE,
            recoil=True,
        )
        values = {
            "one_minus_thrust": 1.0 - thrust,
            "sphericity": tensor_shapes["sphericity"],
            "aplanarity": tensor_shapes["aplanarity"],
            "c_parameter": tensor_shapes["c_parameter"],
            "d_parameter": tensor_shapes["d_parameter"],
            "one_minus_isotropy": 1.0 - isotropy,
        }
        for name, value in values.items():
            if np.isfinite(value):
                histograms[name] += np.histogram(
                    value, HISTOGRAM_SPECS[name]["bins"]
                )[0]

    return histograms


def _event_batches(input_file, cuts):
    """Read each event once and send selected arrays to workers."""
    batch = []
    for particles in reader(input_file):
        selected = apply_cuts(particles, cuts)
        if selected is None:
            continue

        momenta = np.column_stack(
            (selected["px"], selected["py"], selected["pz"])
        )
        batch.append((momenta, selected["energy"]))
        if len(batch) == _BATCH_SIZE:
            yield batch
            batch = []

    if batch:
        yield batch


def collect_histograms(input_file, cuts, *, cpus=1):
    """Combine raw counts from workers, then normalize each observable."""
    if isinstance(cpus, bool) or not isinstance(cpus, int) or cpus < 1:
        raise ValueError("cpus must be a positive integer")

    histograms = build_histograms(HISTOGRAM_SPECS)
    batches = iter(_event_batches(input_file, cuts))

    def merge(counts):
        for name in histograms:
            histograms[name] += counts[name]

    if cpus == 1:
        _initialize_worker()
        for batch in batches:
            merge(_process_batch(batch))
    else:
        with ProcessPoolExecutor(
            max_workers=cpus,
            mp_context=get_context("spawn"),
            initializer=_initialize_worker,
        ) as executor:
            pending = set()
            exhausted = False
            while pending or not exhausted:
                # Bound queued batches rather than loading the full input.
                while not exhausted and len(pending) < 2 * cpus:
                    try:
                        batch = next(batches)
                    except StopIteration:
                        exhausted = True
                        break
                    pending.add(executor.submit(_process_batch, batch))

                if not pending:
                    break

                completed, pending = wait(pending, return_when=FIRST_COMPLETED)
                for future in completed:
                    merge(future.result())

    for name, counts in histograms.items():
        density = counts.astype(float)
        total = counts.sum()
        if total:
            density /= total * np.diff(HISTOGRAM_SPECS[name]["bins"])
        histograms[name] = density

    return histograms


def run(samples, output_dir, cuts, cpus=1):
    sample_histograms = collect_samples(
        samples, cuts, partial(collect_histograms, cpus=cpus)
    )

    plot_sample_histogram_grid(
        sample_histograms=sample_histograms,
        specs=HISTOGRAM_SPECS,
        names=list(HISTOGRAM_SPECS),
        output_dir=output_dir,
        filename="event_shape_distributions_parallel",
        num_cols=3,
    )
