import hashlib
import json
import unittest

import numpy as np
from scipy.optimize import minimize_scalar

from rtn_screen import LATER, experiment, frame, shifted, offsets, windows
from planner import LIMIT, burn, crossing, fixture, orbit


class RtnTests(unittest.TestCase):
    def test_axes(self):
        basis = frame([0, 1, 0, 0, 2, 1])
        np.testing.assert_array_equal(basis, [[0, 1, 0], [0, 0, 1], [1, 0, 0]])
        with self.assertRaises(ValueError):
            frame([1, 0, 0, 2, 0, 0])

    def test_dates(self):
        text = LATER.read_text()
        self.assertEqual(hashlib.sha256(text.encode()).hexdigest(),
                         "47558feabcff7734fc196b01ed0cb7d5b335e7a6f8534b33fddc2ec3b0218607")
        with self.assertRaises(ValueError):
            windows(text)
        with self.assertRaises(ValueError):
            windows(text.replace("17:03", "17:04"), later=True)

    def test_replay(self):
        saved = json.loads(LATER.with_name("rtn_screen.json").read_text())
        result = experiment()
        for key in ("training_rtn_m", "later_rtn_m"):
            np.testing.assert_allclose(result[key], saved[key], atol=.001)
        for i, case in enumerate(result["cases"]):
            expected = saved["cases"][i]
            self.assertEqual(case["selected_dv"], expected["selected_dv"])
            self.assertEqual(case["later"][0]["passed"], i == 0)
            for key in ("design", "later"):
                np.testing.assert_allclose([r["checks"] for r in case[key]],
                                           [r["checks"] for r in expected[key]], atol=.01, rtol=0)
        self.assertEqual(result["cases"][1]["selected_dv"], [.02, .02])

    def test_local_minimum(self):
        delta = offsets(windows(LATER.read_text(), later=True)[:1], 1.)[0, -1]
        y, _ = fixture()
        z = crossing(orbit(burn(y, .03)), 8537.87, 1.1)
        a = orbit(burn(y, .02), step=30.)
        b = shifted(z, delta, 30.)
        anchor = orbit(z, step=30.)(7200.)
        np.testing.assert_allclose(frame(anchor) @ (b(7200.)[:3] - anchor[:3]),
                                   delta, atol=.001)
        def distance(dt):
            t = 8537.87 + dt
            return np.linalg.norm(a(t)[:3] - b(t)[:3])
        res = minimize_scalar(distance, bounds=(-1., 1.), method="bounded",
                              options={"xatol": 1e-9})
        self.assertTrue(res.success)
        self.assertLess(res.fun, LIMIT)
        self.assertAlmostEqual(res.fun, 146.28, delta=.1)
