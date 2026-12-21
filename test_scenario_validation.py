import json
from pathlib import Path
import unittest
import numpy as np
from planner import LIMIT
from scenario_validation import CASES, CANDIDATES, scenario, rk4_chords


class ScenarioTests(unittest.TestCase):
    def test_artifact_invariants(self):
        path = Path(__file__).with_name("scenario_validation.json")
        data = json.loads(path.read_text())
        self.assertEqual([x["scenario"] for x in data], [c[0] for c in CASES])
        for item in data:
            rows = item["nominal_rows"]
            self.assertEqual([r["dv"] for r in rows], list(CANDIDATES))
            eligible = [r for r in rows if r["passed"]]
            expected = min(eligible, key=lambda x:x["fuel_g"],default=None)
            self.assertEqual(item["selected_dv"], None if expected is None else expected["dv"])
            self.assertLess(item["max_dop853_rk4_half_s_delta_m"], 2.)
            for row in rows:
                self.assertEqual(row["passed"], all(v[0]>=LIMIT for v in row["checks"].values()))
        self.assertIsNone(data[-1]["selected_dv"])
        self.assertTrue(any(x["omitted_secondary_separation_m"] is not None
                            and x["omitted_secondary_separation_m"]<LIMIT for x in data))

    def test_rk4_shape_and_invalid_step(self):
        y, objects = scenario(CASES[0])
        arr = rk4_chords(y, objects, grid=(0.,), duration=10.)
        self.assertEqual(arr.shape, (1, 2))
        self.assertTrue(np.all(np.isfinite(arr)))
        with self.assertRaises(ValueError):
            rk4_chords(y, objects, duration=10., dt=3.)


if __name__ == "__main__":
    unittest.main()
