import json
import unittest
from pathlib import Path
import numpy as np

from gnss_dense import HERE, initialize, inertial_positions, read_fixture
from gnss_windows import replay


class WindowChecks(unittest.TestCase):
    def setUp(self):
        self.data = read_fixture((HERE / "gnss_code.txt").read_text(), 73)
        self.grgs = read_fixture((HERE / "gnss_grgs.txt").read_text(), 55)

    def test_domain_and_history_blindness(self):
        for kwargs in ({"starts": ()}, {"starts": (7,)}, {"starts": (61,)},
                       {"history": 2}, {"horizon": 0}, {"step": 0}):
            with self.assertRaises(ValueError):
                replay(self.data, **kwargs)
        altered = self.data.copy()
        altered[37:] = np.nan
        # A run at 21:00 uses no future positions for its state estimate.
        a = inertial_positions(self.data)
        b = inertial_positions(altered[:37])
        np.testing.assert_array_equal(a[28:37], b[28:37])

    def test_replay_metrics(self):
        saved = json.loads((HERE / "gnss_windows.json").read_text())
        actual = replay(self.data)
        self.assertEqual(actual["starts"], [12, 24, 36])
        self.assertEqual(actual["epochs"], 73)
        for got, want in zip(actual["rows"], saved["rows"]):
            self.assertEqual(got["start_epoch"], want["start_epoch"])
            np.testing.assert_allclose(got["max_position_error_m"],
                                       want["max_position_error_m"], atol=1e-8)
            for gp, wp in zip(got["pairs"], want["pairs"]):
                self.assertEqual(gp["sample_min_offset_s"], wp["sample_min_offset_s"])
                self.assertAlmostEqual(gp["max_sample_range_error_m"],
                                       wp["max_sample_range_error_m"], places=8)
        # The third fixed start contains a future sampled minimum for G03/G05.
        self.assertEqual(actual["rows"][2]["pairs"][1]["sample_min_offset_s"], 3600)
        self.assertGreater(actual["rows"][2]["pairs"][1]["sample_min_m"], 4.9e7)

    def test_second_product_has_same_protocol(self):
        result = replay(self.grgs)
        self.assertEqual(result["epochs"], 55)
        self.assertEqual([r["start_epoch"] for r in result["rows"]], [12, 24, 36])
        self.assertTrue(all(np.isfinite(r["max_position_error_m"]).all() for r in result["rows"]))
