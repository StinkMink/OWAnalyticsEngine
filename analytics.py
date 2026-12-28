"""OWAnalyticsEngine 0.1: offline telemetry ingestion and analysis (stdlib only)."""
import argparse
import json
import math
from pathlib import Path
from collections import defaultdict

def validate(row):
    if not isinstance(row, dict):
        raise ValueError('record must be an object')
    for k in ('match_id', 'player_id', 'hero', 'patch'):
        if not isinstance(row.get(k), str) or not row[k].strip():
            raise ValueError(f'{k} must be a nonempty string')
    for k in ('time_s', 'damage', 'healing', 'ult_pct'):
        v = row.get(k)
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v < 0:
            raise ValueError(f'{k} must be a finite nonnegative number')
    if row['ult_pct'] > 100:
        raise ValueError('ult_pct must be between 0 and 100')
    if 'reset' in row and not isinstance(row['reset'], bool):
        raise ValueError('reset must be boolean')
    return row

def read_rows(stream):
    for line_no, line in enumerate(stream, 1):
        if not line.strip():
            continue
        try:
            yield validate(json.loads(line))
        except (ValueError, TypeError) as e:
            raise ValueError(f'line {line_no}: {e}') from e

def intervals(rows):
    previous = {}
    for r in rows:
        key = (r['match_id'], r['player_id'])
        p = previous.get(key)
        previous[key] = r
        if not p or r.get('reset') or p['hero'] != r['hero'] or p['patch'] != r['patch']:
            continue
        dt = r['time_s'] - p['time_s']
        d = r['damage'] - p['damage']
        h = r['healing'] - p['healing']
        u = r['ult_pct'] - p['ult_pct']
        if dt <= 0 or d < 0 or h < 0 or u < 0 or p['ult_pct'] >= 100 or r['ult_pct'] >= 100:
            continue
        yield {'match_id': r['match_id'], 'player_id': r['player_id'], 'hero': r['hero'],
               'patch': r['patch'], 'dt': dt, 'damage': d, 'healing': h, 'ult_pct_delta': u}

def report(rows):
    groups = defaultdict(list)
    for x in intervals(rows):
        groups[(x['patch'], x['hero'])].append(x)
    out = []
    for (patch, hero), xs in sorted(groups.items()):
        out.append({'patch': patch, 'hero': hero, 'intervals': len(xs),
                    'matches': len({x['match_id'] for x in xs}),
                    'seconds': sum(x['dt'] for x in xs),
                    'damage': sum(x['damage'] for x in xs),
                    'healing': sum(x['healing'] for x in xs),
                    'observed_ult_percentage_points': sum(x['ult_pct_delta'] for x in xs)})
    return out

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest='command', required=True)
    for name in ('validate', 'report', 'intervals'):
        p = sub.add_parser(name)
        p.add_argument('input', type=Path)
        if name != 'validate':
            p.add_argument('-o', '--output', type=Path)
    args = ap.parse_args()
    try:
        with args.input.open(encoding='utf-8') as f:
            rows = list(read_rows(f))
        if args.command == 'validate':
            print(f'Valid records: {len(rows)}')
            return
        if args.output and args.output.resolve() == args.input.resolve():
            raise ValueError('output must not overwrite input')
        if args.command == 'report':
            result = json.dumps(report(rows), indent=2) + '\n'
        else:
            result = ''.join(json.dumps(x) + '\n' for x in intervals(rows))
        if args.output:
            args.output.write_text(result, encoding='utf-8')
        else:
            print(result, end='')
    except (OSError, ValueError) as e:
        ap.exit(1, f'Error: {e}\n')

if __name__ == '__main__':
    main()
