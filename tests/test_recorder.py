import json
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from recorder import Recorder, check_event
from analytics import intervals

def event(t, kind='snapshot', **kw):
    return dict(type=kind, match_id='m', player_id='1', hero='Ana', patch='test',
                time_s=t, damage=t*10, healing=t*20, ult_pct=t, **kw)

class RecorderTests(unittest.TestCase):
    def test_activation_breaks_interval(self):
        with tempfile.TemporaryDirectory() as d:
            r = Recorder(d)
            for e in [event(0), event(1, 'ultimate_used'), event(2), event(3)]:
                r.write(e)
            r.close()
            rows = [json.loads(x) for x in (Path(d)/'snapshots.jsonl').read_text().splitlines()]
            self.assertTrue(rows[1]['reset'])
            self.assertEqual(len(list(intervals(rows))), 1)
            self.assertEqual(len((Path(d)/'events.jsonl').read_text().splitlines()), 4)

    def test_reject_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            r = Recorder(d)
            r.write(event(2))
            with self.assertRaises(ValueError):
                r.write(event(1))
            r.close()
            with self.assertRaises(FileExistsError):
                Recorder(d)

    def test_confidence(self):
        with self.assertRaises(ValueError):
            check_event(event(0, confidence=1.2))
        check_event(event(0, confidence=0.8))

if __name__ == '__main__':
    unittest.main()
