import json
from pathlib import Path
import unittest
import numpy as np

from kepler_check import INITIAL, TRAFFIC, FINE, experiment, kepler, minimum
from planner import LIMIT, choose, execution_sweep


class KeplerChecks(unittest.TestCase):
    def test_signed_apsis(self):
        for dv in FINE:
            state = INITIAL.copy()
            state[4] += dv
            np.testing.assert_allclose(kepler(0., dv), state, rtol=0, atol=1e-8)

    def test_sampling_and_secondary(self):
        for dv in (.04, -.033, -.034, 0.):
            for target in TRAFFIC.values():
                np.testing.assert_allclose(minimum(dv, target), minimum(dv, target, 5200),
                                           rtol=0, atol=1e-5)
        self.assertGreater(minimum(.04, TRAFFIC["primary"])[0], LIMIT)
        self.assertLess(minimum(.04, TRAFFIC["secondary"])[0], LIMIT)

    def test_execution_input(self):
        for scales in ((), (0.,), (-1.,), (np.nan,)):
            with self.assertRaises(ValueError):
                execution_sweep(INITIAL, {"same": INITIAL}, scales=scales)
        rows = execution_sweep(INITIAL, {"same": INITIAL}, grid=(0.,), duration=1.)
        self.assertIsNone(choose(rows))

    def test_decisions(self):
        result = experiment()
        saved = json.loads(Path(__file__).with_name("kepler_check.json").read_text())
        for key, dv in (("coarse", -.04), ("fine", -.033)):
            case = result[key]
            self.assertEqual(case["mismatches"], [])
            self.assertEqual(case["reference_dv"], dv)
            self.assertEqual(case["selected"]["dv"], dv)
            self.assertLess(case["max_range_delta_m"], .011)
            self.assertLess(case["max_time_delta_s"], .001)
            self.assertLess(case["max_fuel_delta_g"], 1e-12)
        self.assertEqual(result["scaled_mismatches"], [])
        self.assertEqual(result["scaled_reference"], -.034)
        self.assertEqual(result["scaled_choice"]["dv"], -.034)
        self.assertLess(result["nominal_replay"]["lower_m"][0], LIMIT)
        self.assertGreater(min(result["scaled_choice"]["lower_m"]), LIMIT)
        for key in ("nominal_replay", "scaled_choice"):
            np.testing.assert_allclose(result[key]["lower_m"], saved[key]["lower_m"],
                                       rtol=0, atol=.01)
