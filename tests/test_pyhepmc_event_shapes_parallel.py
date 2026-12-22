"""Check parallel reduction, CPU configuration, and figure-only output."""

from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

import numpy as np
from mucoll_event_shapes import sphere_reference

from pyhepmc_plots import run as driver
from pyhepmc_plots.plot import event_shapes, event_shapes_parallel as parallel


CUTS = {
    "min_theta": None,
    "max_theta": None,
    "min_energy": None,
    "min_event_energy": None,
    "remove_neutrinos": False,
}


def particles(momenta, energies=None):
    p = np.asarray(momenta, dtype=float).reshape(-1, 3)
    return {
        "pdg": np.full(len(p), 211),
        "energy": np.linalg.norm(p, axis=1) if energies is None else np.asarray(energies),
        "px": p[:, 0], "py": p[:, 1], "pz": p[:, 2],
        "theta": np.degrees(np.arctan2(np.hypot(p[:, 0], p[:, 1]), p[:, 2])),
    }


def events():
    # Include a partial batch and observables with different valid-entry counts.
    return [
        particles([]),
        particles([[0, 0, 0]]),
        particles([[0, 0, 1]]),
        particles([[0, 0, 1], [0, 0, -1]]),
        particles([[0, 0, 1], [0, 0, -1]], energies=[3.0, 2.0]),
        particles([[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]]),
        particles([[1, 0, 0], [0, 2, 0], [0, 0, 3]]),
    ]


class ParallelEventShapeTests(unittest.TestCase):
    def collect(self, data, cuts=None, cpus=1):
        # Reading stays in the parent; real arrays cross the process boundary.
        with patch.object(parallel, "reader", return_value=iter(data)):
            with patch.object(parallel, "_BATCH_SIZE", 2):
                return parallel.collect_histograms(
                    "unused.hepmc", cuts or CUTS, cpus=cpus
                )

    def test_spawned_batches_match_serial_at_nval4(self):
        data = events()
        with patch.object(event_shapes, "reader", return_value=iter(data)):
            with patch.object(event_shapes, "sphere_reference", return_value=sphere_reference(4)):
                expected = event_shapes.collect_histograms("unused.hepmc", CUTS)

        for cpus in (1, 2):
            with self.subTest(cpus=cpus):
                actual = self.collect(data, cpus=cpus)
                for name in expected:
                    np.testing.assert_array_equal(actual[name], expected[name])
                    area = np.sum(
                        actual[name] * np.diff(parallel.HISTOGRAM_SPECS[name]["bins"])
                    )
                    self.assertAlmostEqual(area, 1.0)

    def test_cuts_and_partial_batch(self):
        data = [particles([[0, 0, 0.5]]), events()[5], events()[3]]
        actual = self.collect(data, cuts={**CUTS, "min_event_energy": 1})
        expected = self.collect(data[1:])
        for name in expected:
            np.testing.assert_array_equal(actual[name], expected[name])

    def test_empty_and_rejected_inputs_remain_finite_zero(self):
        for data in ([], [particles([[0, 0, 0.5]])]):
            actual = self.collect(data, cuts={**CUTS, "min_event_energy": 1})
            for counts in actual.values():
                self.assertTrue(np.all(np.isfinite(counts)))
                np.testing.assert_array_equal(counts, 0)

    def test_worker_exceptions_reach_the_caller(self):
        with self.assertRaises(ValueError):
            self.collect([particles([[np.nan, 0, 1]])], cpus=2)

    def test_run_writes_only_the_final_figure(self):
        sample = {"label": "test sample", "input_file": "unused.hepmc"}
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(parallel, "reader", return_value=iter(events())):
                parallel.run([sample], directory, CUTS, cpus=1)
            output = Path(directory)
            self.assertEqual(
                [path.name for path in output.iterdir()],
                ["event_shape_distributions_parallel.png"],
            )
            self.assertGreater(
                (output / "event_shape_distributions_parallel.png").stat().st_size,
                1000,
            )

    def test_driver_passes_configured_cpus_to_parallel_plot(self):
        serial_plot, parallel_plot = Mock(), Mock()
        with tempfile.TemporaryDirectory() as directory:
            config = {
                "cpus": 32, "samples": [], "cuts": CUTS,
                "output_dir": directory,
                "plots": ["event_shapes", "event_shapes_parallel"],
            }
            with patch.object(driver, "CONFIG", config):
                with patch.object(driver, "PLOTS", {
                    "event_shapes": serial_plot,
                    "event_shapes_parallel": parallel_plot,
                }):
                    driver.main()
            serial_plot.assert_called_once_with(
                samples=[], output_dir=Path(directory), cuts=CUTS,
            )
            parallel_plot.assert_called_once_with(
                samples=[], output_dir=Path(directory), cuts=CUTS, cpus=32,
            )

    def test_invalid_cpu_counts_fail_before_reading(self):
        for cpus in (0, -1, 1.5, True):
            with self.subTest(cpus=cpus), patch.object(parallel, "reader") as read:
                with self.assertRaises(ValueError):
                    parallel.collect_histograms("unused.hepmc", CUTS, cpus=cpus)
                read.assert_not_called()


if __name__ == "__main__":
    unittest.main()
