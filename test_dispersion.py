import json
import unittest
from planner import GRID, LIMIT, choose
from dispersion import run


class EnsembleTests(unittest.TestCase):
    def test_artifacts(self):
        for path in ['ensemble.json','holdout.json']:
            with open(path) as f:
                data=json.load(f)
            self.assertEqual([x['dv'] for x in data['results']],list(GRID))
            self.assertEqual(data['selected'],choose(data['results']))
            for r in data['results']:
                self.assertLessEqual(r['observed_under_limit'],r['below_with_margin'])
                if r['passed']:
                    self.assertGreaterEqual(r['min_chord_m'],LIMIT+data['margin_m'])

    def test_invalid_steps(self):
        self.assertRaises(ValueError,run,n=0)
        self.assertRaises(ValueError,run,dt=7)
