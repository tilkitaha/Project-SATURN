import json
from pathlib import Path
import unittest

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import minimize_scalar

from differential_drag import experiment
from planner import burn, fixture, rhs


class DifferentialDrag(unittest.TestCase):
    def test_domain(self):
        for args in (dict(grid=[]), dict(factors=[np.nan]), dict(scales=[0]),
                     dict(step=np.inf), dict(tol=-1)):
            with self.assertRaises(ValueError):
                experiment(**args)

    def test_replay(self):
        saved = json.loads(Path(__file__).with_name("differential_drag.json").read_text())
        result = experiment()
        self.assertEqual(result["selected"], dict(shared=-.02, separate=-.02))
        self.assertEqual(result["selected"], saved["selected"])
        self.assertEqual(len(result["rows"]), 11)
        for actual, expected in zip(result["rows"], saved["rows"], strict=True):
            self.assertEqual(actual["dv"], expected["dv"])
            self.assertAlmostEqual(actual["fuel_g"], expected["fuel_g"])
            for mode, count in (("shared", 9), ("separate", 81)):
                a, b = actual[mode], expected[mode]
                self.assertEqual(a["total"], count)
                self.assertEqual(a["unresolved"], 0)
                self.assertEqual(a["below"], b["below"])
                self.assertEqual(a["passed"], a["below"] == 0)
                for key in ("lower_m", "upper_m"):
                    self.assertAlmostEqual(a["worst"][key], b["worst"][key], delta=.02)
            if actual["dv"] == .04:
                self.assertTrue(actual["shared"]["passed"])
                self.assertEqual(actual["separate"]["below"], 6)
                self.assertEqual(actual["separate"]["worst"]["target"], "secondary")

    def test_rk45_local_check(self):
        # Equivalent Cd*A/m changes, fixed atmospheric density. Same force law.
        y, targets = fixture()
        def integrate(state, factor):
            sol = solve_ivp(lambda t, z: rhs(t, z, area_cd_mass=.02*factor),
                            (0., 8540.), state, dense_output=True, max_step=5.,
                            method="RK45", rtol=1e-12, atol=1e-9)
            self.assertTrue(sol.success)
            return sol.sol
        target = integrate(targets["secondary"], .5)
        for factor, expected in ((.5, 440.22), (2., 115.89)):
            path = integrate(burn(y, .04*.98), factor)
            def distance(dt):
                t = 8537.87 + dt
                return np.linalg.norm(path(t)[:3]-target(t)[:3])
            res = minimize_scalar(distance, bounds=(-1., 1.), method="bounded",
                                  options={"xatol": 1e-10})
            self.assertTrue(res.success)
            self.assertAlmostEqual(res.fun, expected, delta=.02)
