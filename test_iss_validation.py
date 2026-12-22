import hashlib
import json
import unittest

import numpy as np

from iss_validation import DATA, HORIZONS, evaluate, windows
from planner import orbit


class IssTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = DATA.read_text()
        cls.arcs = windows(cls.text)
        cls.results = evaluate(cls.arcs)

    def test_source_and_format(self):
        self.assertEqual(hashlib.sha256(self.text.encode()).hexdigest(),
                         "ff50487e20208b92029afdee0b136e7ba1c1bfd4ab2c4f16ddc67a822bd463a1")
        for bad in (self.text.replace("16:20", "16:00"), self.text.splitlines()[0],
                    self.text.replace(self.text.split()[1], "nan"),
                    self.text.replace(self.text.split()[1], "6800000")):
            with self.assertRaises(ValueError):
                windows(bad)

    def test_future_only_changes_score(self):
        changed = self.arcs[:1].copy()
        changed[0, 1:, 0] += 1000
        result = evaluate(changed)[0]
        self.assertEqual(result["density_endpoint_distance_m"],
                         self.results[0]["density_endpoint_distance_m"])
        self.assertGreater(result["position_error_m"]["nominal"][0], 950)

    def test_reproduce_and_drag_counterexample(self):
        saved = json.loads(DATA.with_name("iss_validation.json").read_text())
        self.assertEqual(saved["horizon_s"], HORIZONS.tolist())
        self.assertEqual(len(saved["arcs"]), 3)
        delta = []
        for actual, expected in zip(self.results, saved["arcs"]):
            e = actual["position_error_m"]
            for name in e:
                np.testing.assert_allclose(e[name], expected["position_error_m"][name],
                                           atol=.01, rtol=0)
            np.testing.assert_allclose(actual["density_endpoint_distance_m"],
                                       expected["density_endpoint_distance_m"], atol=.01, rtol=0)
            delta.append(e["nominal"][-1] - e["j2"][-1])
        self.assertEqual(sum(d > 0 for d in delta), 2)

    def test_drag_parameter(self):
        state = self.arcs[0, 0]
        for bad in (-1, np.nan, np.inf):
            with self.assertRaises(ValueError):
                orbit(state, area_cd_mass=bad)
        np.testing.assert_allclose(orbit(state, 600, area_cd_mass=0)(600),
                                   orbit(state, 600, density=0)(600), atol=1e-7, rtol=0)
