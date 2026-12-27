import hashlib
import unittest
import numpy as np
from pair_check import DATA, experiment, initialize, read_pair, reference


class PairChecks(unittest.TestCase):
    def test_fixture(self):
        self.assertEqual(hashlib.sha256(DATA.read_bytes()).hexdigest(),
                         "c37ee333a5afd52d16c1ecfe7712691d940bd4785d038b91e939590716bb3b6c")
        raw = DATA.read_text()
        for bad in (raw.replace("01:45", "02:00"), raw.replace("-18913.897118", "nan"),
                    raw.replace("-18913.897118", "-18913897"), raw.split("\n", 1)[1]):
            with self.assertRaises(ValueError):
                read_pair(bad)

    def test_history_only(self):
        data = read_pair(DATA.read_text())
        states = initialize(data[:9])
        data[9:] = np.nan
        np.testing.assert_array_equal(initialize(data[:9]), states)
        with self.assertRaises(ValueError):
            initialize(data)

    def test_analytic_minima(self):
        data = np.zeros((20, 2, 3))
        for t, expected in ((3333., 3333.), (-100., 0.), (8000., 7200.)):
            data[:, 0, 0] = (np.arange(20)-8)*900-t
            data[:, 0, 1] = 100
            result = reference(data, 7)
            self.assertAlmostEqual(result["seconds"], expected, places=5)
            self.assertAlmostEqual(result["range_m"], np.hypot(expected-t, 100), places=5)

    def test_replay(self):
        result = experiment()
        ref = result["reference15"]
        self.assertAlmostEqual(ref["seconds"], 3386.024, places=3)
        self.assertAlmostEqual(ref["range_m"], 114451.623, places=3)
        self.assertEqual(result["sample_seconds"], 3600)
        self.assertAlmostEqual(result["sample_min_m"], 1121214.088, places=3)
        for key in ("reference13", "without_center"):
            self.assertLess(abs(ref["range_m"]-result[key]["range_m"]), .1)
            self.assertLess(abs(ref["seconds"]-result[key]["seconds"]), .001)
        for run in result["runs"]:
            self.assertLess(abs(run["time_delta_s"]), .01)
            self.assertTrue(-13 < run["range_delta_m"] < -11)
        a, b, _ = result["runs"]
        self.assertLess(abs(a["range_delta_m"]-b["range_delta_m"]), .001)
