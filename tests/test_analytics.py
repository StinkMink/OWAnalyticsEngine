import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from analytics import validate, intervals, report

def row(t, d=0, h=0, u=0, **kw):
    return dict(match_id='m', player_id='p', hero='Ana', patch='test', time_s=t,
                damage=d, healing=h, ult_pct=u, **kw)

class Tests(unittest.TestCase):
    def test_interval(self):
        xs = list(intervals([row(0), row(10, 100, 200, 12)]))
        self.assertEqual(xs[0]['healing'], 200)
        self.assertEqual(report([row(0), row(10, 100, 200, 12)])[0]['intervals'], 1)

    def test_reset_and_cap(self):
        self.assertEqual(list(intervals([row(0, u=90), row(1, u=100), row(2, u=5)])), [])
        self.assertEqual(list(intervals([row(0), row(1, u=1, reset=True)])), [])

    def test_switch(self):
        r = row(1, u=1)
        r['hero'] = 'Mercy'
        self.assertEqual(list(intervals([row(0), r])), [])

    def test_invalid(self):
        with self.assertRaises(ValueError):
            validate(row(0, u=101))
        with self.assertRaises(ValueError):
            validate(row(0, d=float('nan')))

if __name__ == '__main__':
    unittest.main()
