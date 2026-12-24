import hashlib
import json
import unittest
import numpy as np

from planner import LIMIT, GRID, fuel
from sentinel_check import DATA, FROZEN, arcs, residuals, experiment, screen


class SentinelTests(unittest.TestCase):
    def test_source(self):
        text = DATA.read_text()
        self.assertEqual(hashlib.sha256(text.encode()).hexdigest(),
                         "429c704bf988e12b91b478bfd164fee5f77af37a587aa7bd987e10a60a2468e7")
        with self.assertRaises(ValueError):
            arcs(text.replace("T02:00:02", "T02:00:03"))

    def test_spin_velocity(self):
        a = arcs(DATA.read_text())
        finite_difference = (a[:, :, 2, :3] - a[:, :, 0, :3]) / 20
        error = np.linalg.norm(finite_difference - a[:, :, 1, 3:], axis=-1)
        self.assertLess(error.max(), .15)

    def test_no_future_fit(self):
        a = arcs(DATA.read_text())
        before = residuals(a, 1)
        a[0, 1, 1, 3] += 1
        change = residuals(a, 1) - before
        self.assertAlmostEqual(np.linalg.norm(change[0, 3:]), 1)
        np.testing.assert_array_equal(change[:, :3], 0)
        np.testing.assert_array_equal(change[1:], 0)

    def test_grid_and_replay(self):
        saved = json.loads(DATA.with_name("sentinel_check.json").read_text())
        current = experiment()
        for key, values in current["rtn_by_density"].items():
            np.testing.assert_allclose(values, saved["rtn_by_density"][key], atol=1e-4)
        for i, case in enumerate(current["cases"]):
            for mode, row in case.items():
                ref = saved["cases"][i][mode]
                lower = row["min_lower_m"]
                eligible = [dv for dv in GRID if lower[str(dv)] >= LIMIT]
                self.assertEqual(min(eligible, key=fuel), row["selected_dv"])
                self.assertEqual(row["selected_dv"], FROZEN[i])
                self.assertEqual(ref["selected_dv"], row["selected_dv"])
                self.assertTrue(row["frozen"]["passed"])
                for key in lower:
                    self.assertAlmostEqual(lower[key], ref["min_lower_m"][key], delta=.01)
                np.testing.assert_allclose(row["frozen"]["checks"], ref["frozen"]["checks"],
                                           atol=.01, rtol=0)
        self.assertGreater(current["cases"][1]["position"]["min_lower_m"]["0.04"], LIMIT)
        self.assertLess(current["cases"][1]["paired"]["min_lower_m"]["0.04"], LIMIT)

    def test_refined_encounter(self):
        errors = residuals(arcs(DATA.read_text()), 1)
        row, = screen(errors, grid=(.04,), step=30, tol=.001, offset=True)
        self.assertAlmostEqual(row["checks"][2][1], 55.858, delta=.01)
        self.assertFalse(row["passed"])
