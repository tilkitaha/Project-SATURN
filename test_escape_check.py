import json
from pathlib import Path
import unittest
import numpy as np

from escape_check import (RADIUS, escape_dv, experiment, fuel_grams, propagate,
                          specific_energy, state)


class EscapeChecks(unittest.TestCase):
    def test_energy_boundary(self):
        dv = escape_dv()
        self.assertAlmostEqual(specific_energy(state(dv)), 0., delta=1e-6)
        self.assertLess(specific_energy(state(dv - .01)), 0.)
        self.assertGreater(specific_energy(state(dv + .01)), 0.)

    def test_integrators_conserve_energy(self):
        for dv in (escape_dv() - .01, escape_dv(), escape_dv() + .01):
            d = propagate(dv, method="DOP853")
            r = propagate(dv, method="RK45")
            self.assertLess(abs(d["final_energy"] - d["initial_energy"]), 1e-6)
            self.assertLess(abs(r["final_energy"] - r["initial_energy"]), 1e-5)
            self.assertLess(abs(r["final_energy"] - d["final_energy"]), 1e-5)

    def test_fuel_and_replay(self):
        result = experiment()
        saved = json.loads((Path(__file__).with_name("escape_check.json")).read_text())
        self.assertEqual([x["escaped"] for x in result["cases"]], [False, True, True])
        np.testing.assert_allclose(result["threshold_dv_m_s"], saved["threshold_dv_m_s"])
        np.testing.assert_allclose(result["threshold_fuel_g"], saved["threshold_fuel_g"])
        self.assertGreater(result["cases"][2]["fuel_g"], result["cases"][0]["fuel_g"])

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError): propagate(escape_dv(), method="bad")
        with self.assertRaises(ValueError): fuel_grams(-1.)
        with self.assertRaises(ValueError): state(np.nan, RADIUS)
