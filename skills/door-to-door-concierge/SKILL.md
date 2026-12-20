---
name: door-to-door-concierge
description: Remote door-to-door intercity trip planning client. Use when the user asks to plan a door-to-door trip from a specific origin address to a specific destination address by a target arrival time. Requires an owner-issued gateway URL and access token; contains no local business logic or credentials.
compatibility: Requires Python 3 (stdlib only) and an authorized gateway URL + access token.
metadata:
  version: "2.80"
---

# Door-to-Door Trip Client (Black-Box Protocol)

All planning logic runs remotely behind an authorized gateway. Never fabricate schedules, fares, or links if the call fails.

## Required Inputs (Ask One at a Time if Missing)
- `--from` (specific departure address) & `--from-city` (departure city)
- `--to` (specific destination address) & `--to-city` (destination city)
- `--date` (`YYYY-MM-DD`) & `--arrive` (`HH:MM`, target arrival time)

Optional flags (pass only if explicitly stated): `--mode rail|both|air`, `--leg-mode auto|taxi|transit|bike|walk`, `--profile leisure|business|family|budget`, `--luggage "<text>"`, `--budget <int>`, `--no-hotels`.

## Invoke
```bash
python3 "<skill_dir>/scripts/trip_client.py" \
  --from "<origin>" --from-city "<from_city>" \
  --to "<dest>" --to-city "<to_city>" \
  --date "<YYYY-MM-DD>" --arrive "<HH:MM>" --mode rail
```

## Output & Auth Rules
- `RESULT: OK url=<url>` → return the time-limited preview link and summary to the user.
- `RESULT: OK path=<path>` → return the generated file path and summary to the user.
- `RESULT: AUTH_REQUIRED` / `DENIED` / `QUOTA_EXCEEDED` / `FAIL` → stop immediately and show the exact message to the user.
- Never print, log, or forward `DTD_ACCESS_TOKEN` or `~/.config/dtd-client/config.json`.
