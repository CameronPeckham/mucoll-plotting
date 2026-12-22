"""Check the physical meaning of the HepMC histogram normalizations."""

from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from pyhepmc_plots import common
from pyhepmc_plots.plot import (
    angular_distributions,
    energy_distributions,
    event_shapes,
    multiplicity,
)


CUTS = {
    "min_theta": None,
    "max_theta": None,
    "min_energy": None,
    "min_event_energy": None,
    "remove_neutrinos": False,
}
MODULES = (angular_distributions, energy_distributions, event_shapes, multiplicity)


def particles(energies):
    energy = np.asarray(energies, dtype=float)
    zeros = np.zeros_like(energy)
    return {
        "pdg": np.full(len(energy), 22),
        "energy": energy,
        "px": energy.copy(), "py": zeros.copy(), "pz": zeros.copy(),
        "pt": energy.copy(), "phi": zeros.copy(),
        "theta": np.full(len(energy), 90.0),
    }


def integral(counts, spec):
    return np.sum(counts * np.diff(spec["bins"]))


class NormalizationTests(unittest.TestCase):
    def collect(self, module, events, cuts=None):
        with patch.object(module, "reader", return_value=iter(events)):
            return module.collect_histograms("unused.hepmc", cuts or CUTS)

    def test_object_spectra_keep_particle_yields_and_count_rejected_events(self):
        events = [particles([2, 4]), particles([0.25])]
        cuts = {**CUTS, "min_event_energy": 1}
        for module in (angular_distributions, energy_distributions):
            histograms = self.collect(module, events, cuts)
            for name, counts in histograms.items():
                if not name.startswith("event_"):
                    with self.subTest(module=module.__name__, histogram=name):
                        # Two selected particles / two processed events.
                        self.assertAlmostEqual(integral(counts, module.HISTOGRAM_SPECS[name]), 1)

    def test_energy_uses_bin_widths_without_renormalizing_object_overflow(self):
        specs = {
            name: {**spec, "bins": np.array([1.0, 3.0, 10.0])}
            for name, spec in energy_distributions.HISTOGRAM_SPECS.items()
        }
        with patch.object(energy_distributions, "HISTOGRAM_SPECS", specs):
            histograms = self.collect(
                energy_distributions, [particles([2, 4, 20]), particles([2])]
            )
        for name, counts in histograms.items():
            with self.subTest(histogram=name):
                if name.startswith("event_"):
                    # Only the second event total is in range: unit area.
                    np.testing.assert_allclose(counts, [0.5, 0])
                    self.assertAlmostEqual(integral(counts, specs[name]), 1)
                else:
                    # Three in-range particles / two events: area 1.5.
                    np.testing.assert_allclose(counts, [0.5, 1 / 14])
                    self.assertAlmostEqual(integral(counts, specs[name]), 1.5)

    def test_multiplicity_is_unit_area_with_unequal_bins_and_overflow(self):
        specs = {"multiplicity": {
            **multiplicity.HISTOGRAM_SPECS["multiplicity"],
            "bins": np.array([-0.5, 0.5, 2.5]),
        }}
        with patch.object(multiplicity, "HISTOGRAM_SPECS", specs):
            histograms = self.collect(
                multiplicity, [particles([]), particles([2, 4]), particles([1, 2, 3])]
            )
        np.testing.assert_allclose(histograms["multiplicity"], [0.5, 0.25])
        self.assertAlmostEqual(integral(histograms["multiplicity"], specs["multiplicity"]), 1)

    def test_event_shapes_normalize_each_observable_over_valid_entries(self):
        shapes = dict.fromkeys(("sphericity", "aplanarity", "c_parameter", "d_parameter"), 0.1)
        with patch.object(event_shapes, "compute_thrust_and_axis", side_effect=[(0.8, None), (np.nan, None)]):
            with patch.object(event_shapes, "compute_tensor_event_shapes", return_value=shapes):
                histograms = self.collect(event_shapes, [particles([2, 4]), particles([2])])
        for name, counts in histograms.items():
            with self.subTest(histogram=name):
                self.assertAlmostEqual(integral(counts, event_shapes.HISTOGRAM_SPECS[name]), 1)

    def test_empty_inputs_and_rejected_selections_stay_finite_zero(self):
        for module in MODULES:
            for events in ([], [particles([])], [particles([0.25])]):
                with self.subTest(module=module.__name__, events=len(events)):
                    histograms = self.collect(module, events, {**CUTS, "min_event_energy": 1})
                    for counts in histograms.values():
                        self.assertTrue(np.all(np.isfinite(counts)))
                        self.assertTrue(np.all(counts == 0))

    def test_plotter_preserves_values_and_uses_spec_ylabel(self):
        specs = {"energy": {
            "bins": np.array([1.0, 3.0, 10.0]), "title": "Energy",
            "xlabel": "E [GeV]", "ylabel": "Particles / (event GeV)",
        }}
        counts = np.array([0.5, 1 / 14])
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(common.plt, "close") as close:
                common.plot_sample_histogram_grid(
                    [("sample", {"energy": counts})], specs, ["energy"], directory, "plot"
                )
                fig = close.call_args.args[0]
            try:
                ax = fig.axes[0]
                np.testing.assert_array_equal(ax.patches[0].get_data().values, counts)
                self.assertEqual(ax.get_ylabel(), specs["energy"]["ylabel"])
            finally:
                common.plt.close(fig)
            self.assertTrue((Path(directory) / "plot.png").is_file())


if __name__ == "__main__":
    unittest.main()
