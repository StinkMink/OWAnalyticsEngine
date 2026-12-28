# OWAnalyticsEngine 0.1 — telemetry foundation

Offline, local-only Python 3.9+ (standard library). No game capture, OCR, automatic recording, model fitting or VisorLab integration yet. The included sample is synthetic, not measured game data.

## Run on Windows

```powershell
py -3 analytics.py validate examples/sample.jsonl
py -3 analytics.py report examples/sample.jsonl
py -3 analytics.py intervals examples/sample.jsonl -o intervals.jsonl
py -3 -m unittest discover -s tests -v
```

## Input contract

UTF-8 JSON Lines, one snapshot per line, ordered chronologically per match/player. Fields: `match_id`, `player_id` (use anonymous slot IDs), `hero`, `patch` (strings); `time_s` (monotonic match seconds), `damage`, `healing` (cumulative scoreboard totals), `ult_pct` (observed friendly charge 0–100). Optional `reset: true` starts a new segment at that row. See examples/sample.jsonl. Do not feed inferred enemy charge as ground truth.

The interval exporter skips hero/patch changes, explicit resets, nonpositive time deltas, decreasing stats/charge, and intervals touching 100%. It cannot detect an ult use followed by charge gain if the percentage does not decrease; upstream must flag known activations and switches. OCR noise, missing frames, rounding and charge caps can bias results. Reports are descriptive, not fitted models.

## Next milestones

1. Recorder adapter to VisorLab's recognized scoreboard and friendly ult percentage; save timestamp, confidence, reset and activation events, and patch metadata. Keep raw observations and rejected intervals for auditing.
2. Standalone recorder UI and file import, with explicit local recording controls.
3. Fit passive/damage/healing models on clean cycles, using known hero costs and patch rules; test on held-out matches.
4. Validate against observed ready/activation events and controlled Workshop experiments. Export versioned, confidence-scored parameters only after validation.

No game memory access, input automation, or network calls.
