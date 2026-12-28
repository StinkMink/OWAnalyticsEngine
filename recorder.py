"""Local JSONL telemetry recorder adapter. Reads one event per stdin line."""
import argparse
import json
import math
import sys
from pathlib import Path
from analytics import validate

EVENTS = {'snapshot', 'ultimate_used', 'hero_switch'}

def check_event(event):
    if not isinstance(event, dict) or event.get('type') not in EVENTS:
        raise ValueError('type must be snapshot, ultimate_used or hero_switch')
    for k in ('match_id', 'player_id', 'hero', 'patch'):
        if not isinstance(event.get(k), str) or not event[k].strip():
            raise ValueError(f'{k} must be a nonempty string')
    t = event.get('time_s')
    if isinstance(t, bool) or not isinstance(t, (float, int)) or not math.isfinite(t) or t < 0:
        raise ValueError('time_s must be finite and nonnegative')
    if 'confidence' in event:
        c = event['confidence']
        if isinstance(c, bool) or not isinstance(c, (int, float)) or not math.isfinite(c) or not 0 <= c <= 1:
            raise ValueError('confidence must be between 0 and 1')
    if event['type'] == 'snapshot':
        validate(event)
    return event

class Recorder:
    def __init__(self, directory):
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        self.raw = (self.directory / 'events.jsonl').open('x', encoding='utf-8')
        try:
            self.snap = (self.directory / 'snapshots.jsonl').open('x', encoding='utf-8')
        except OSError:
            self.raw.close()
            (self.directory / 'events.jsonl').unlink()
            raise
        self.pending = set()
        self.last = {}

    def write(self, event):
        check_event(event)
        key = (event['match_id'], event['player_id'])
        if event['time_s'] < self.last.get(key, -1):
            raise ValueError('out-of-order event for player')
        self.raw.write(json.dumps(event, allow_nan=False) + '\n')
        self.raw.flush()
        self.last[key] = event['time_s']
        if event['type'] != 'snapshot':
            self.pending.add(key)
            return
        row = dict(event)
        if key in self.pending:
            row['reset'] = True
        self.snap.write(json.dumps(row, allow_nan=False) + '\n')
        self.snap.flush()
        self.pending.discard(key)

    def close(self):
        self.raw.close()
        self.snap.close()

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('output_directory', type=Path, help='new session directory')
    args = ap.parse_args()
    try:
        recorder = Recorder(args.output_directory)
    except OSError as e:
        ap.exit(1, f'Cannot open session: {e}\n')
    try:
        for n, line in enumerate(sys.stdin, 1):
            if not line.strip():
                continue
            try:
                recorder.write(json.loads(line))
            except (ValueError, TypeError) as e:
                print(f'Line {n} rejected: {e}', file=sys.stderr)
    finally:
        recorder.close()

if __name__ == '__main__':
    main()
