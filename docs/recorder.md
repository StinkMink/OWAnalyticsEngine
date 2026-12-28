# 0.2 recorder adapter (offline prototype)

`recorder.py` accepts JSONL events on standard input. It writes `events.jsonl` (valid raw events) and `snapshots.jsonl` (analysis-ready observations) to a new session directory. Existing files are never overwritten. Supported types: `snapshot`, `ultimate_used`, `hero_switch`. All require match_id, player_id, hero, patch, time_s; snapshots also require damage, healing, ult_pct. Optional confidence is 0–1. Events must be chronological per match/player. Activation and switch events mark the next snapshot as a reset. Invalid input is reported on stderr and skipped. This is a transport prototype, not a live VisorLab connection; it does not capture the game or generate predictions.

PowerShell synthetic demo (choose an unused session directory):

```powershell
Get-Content examples/events.jsonl | py -3 recorder.py sessions/demo-001
py -3 analytics.py report sessions/demo-001/snapshots.jsonl
py -3 -m unittest discover -s tests -v
```

A future VisorLab adapter should send observed friendly data only, with explicit activation/switch events. Confidence is stored, not yet used for filtering. Missing activation events can contaminate intervals. Raw logs contain accepted events only; malformed events are reported on stderr. No network or game memory access.
