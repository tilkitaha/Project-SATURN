import hashlib
import json
import unittest
import numpy as np

from joint_replay import DATA, FROZEN, experiment, read_arcs, residuals, screen


class JointTests(unittest.TestCase):
    def test_source(self):
        text = DATA.read_text()
        self.assertEqual(hashlib.sha256(text.encode()).hexdigest(),
                         "0edfd975e5f996c60a5614955820fcb42459a8f02bf2eb5bc3127abd10b92b51")
        with self.assertRaises(ValueError):
            read_arcs(text.replace("T00:30:02", "T00:30:03"))
        with self.assertRaises(ValueError):
            read_arcs(text.replace("1430.201285", "1400.201285"))

    def test_replay(self):
        current = experiment()
        saved = json.loads(DATA.with_name("joint_replay.json").read_text())
        self.assertEqual([r["density"] for r in current["runs"]], [.5, 1., 2.])
        for run, ref in zip(current["runs"], saved["runs"], strict=True):
            np.testing.assert_allclose(run["rtn"], ref["rtn"], atol=.001, rtol=0)
            for i, case in enumerate(run["cases"]):
                self.assertEqual([r["dv"] for r in case], [FROZEN[i], -.034, .04])
                self.assertEqual([r["passed"] for r in case], [True, True, False])
                self.assertEqual(case[2]["failed_indices"], [[k, (2, 5)[i]] for k in range(3)])
                for row, expected in zip(case, ref["cases"][i], strict=True):
                    self.assertEqual(np.shape(row["lower_m"]), (3, 6))
                    np.testing.assert_allclose(row["lower_m"], expected["lower_m"],
                                               atol=.01, rtol=0)

    def test_refined_counterexamples(self):
        data = read_arcs(DATA.read_text())
        for offset, d, i, dv, expected in [(False, 2., 0, .0392, 47.603),
                                           (True, .5, 3, .0408, 112.133)]:
            delta = residuals(data[i:i+1], d)
            row, = screen(delta, (dv,), 30., .001, offset, density=d)
            self.assertGreater(row["checks"][1][0], 150.)
            self.assertAlmostEqual(row["checks"][2][1], expected, delta=.01)
