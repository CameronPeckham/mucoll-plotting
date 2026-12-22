"""Check 1 - I_sph physics limits and its integration into HepMC histograms."""

import unittest
from unittest.mock import patch

import numpy as np
from mucoll_event_shapes import sphere_reference

from pyhepmc_plots.plot import event_shapes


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


class IsotropyTests(unittest.TestCase):
    def collect(self, events, cuts=None):
        with patch.object(event_shapes, "reader", return_value=iter(events)):
            return event_shapes.collect_histograms("unused.hepmc", cuts or CUTS)

    def test_single_direction_with_recoil_keeps_negative_iota_and_ignores_undefined_events(self):
        histograms = self.collect([
            particles([]), particles([[0, 0, 0]]), particles([[0, 0, 1]]),
        ])
        spec = event_shapes.HISTOGRAM_SPECS["one_minus_isotropy"]
        # Recoil forms an equal polar dijet: I_sph = 1 + 4 / (3 * N_ref).
        iota = -4.0 / (3 * 192)
        index = np.searchsorted(spec["bins"], iota, side="right") - 1
        expected = np.zeros(len(spec["bins"]) - 1)
        expected[index] = 1 / np.diff(spec["bins"])[index]
        np.testing.assert_allclose(histograms["one_minus_isotropy"], expected)
        # One particle defines isotropy, while this package leaves thrust undefined.
        np.testing.assert_array_equal(histograms["one_minus_thrust"], 0)

    def test_recorded_energy_weights_change_the_distribution(self):
        p = [[0, 0, 1], [0, 0, -1]]
        balanced = self.collect([particles(p)])
        weighted = self.collect([particles(p, energies=[3, 2])])
        spec = event_shapes.HISTOGRAM_SPECS["one_minus_isotropy"]
        centers = (spec["bins"][:-1] + spec["bins"][1:]) / 2
        balanced_bin = centers[np.argmax(balanced["one_minus_isotropy"])]
        weighted_bin = centers[np.argmax(weighted["one_minus_isotropy"])]
        # Continuum iota is 0 for equal weights and -0.04 for 3:2 weights.
        self.assertAlmostEqual(balanced_bin, 0.0, delta=0.022)
        self.assertAlmostEqual(weighted_bin, -0.04, delta=0.022)
        self.assertLess(weighted_bin, balanced_bin)
        self.assertAlmostEqual(np.sum(weighted["one_minus_isotropy"] * np.diff(spec["bins"])), 1)

    def test_uniform_reference_populates_one_and_energy_cut_can_reject_it(self):
        reference = sphere_reference(nval=0)
        event = particles(reference[1])
        with patch.object(event_shapes, "sphere_reference", return_value=reference):
            histograms = self.collect([event])
            rejected = self.collect([event], {**CUTS, "min_event_energy": 100})
        bins = event_shapes.HISTOGRAM_SPECS["one_minus_isotropy"]["bins"]
        self.assertAlmostEqual(histograms["one_minus_isotropy"][-1] * np.diff(bins)[-1], 1)
        np.testing.assert_array_equal(histograms["one_minus_isotropy"][:-1], 0)
        self.assertTrue(all(np.all(counts == 0) for counts in rejected.values()))


if __name__ == "__main__":
    unittest.main()
