---
name: door-to-door-concierge-client
description: Door-to-door intercity travel concierge skill (thin client). Use when the user asks for a door-to-door trip plan (specific origin address to specific destination address, departure/arrival timing, taxi vs metro pickup buffers, rail/flight comparison, packing weather checklist, and interactive 3-step concierge itinerary). Calls an owner-authorized gateway via HMAC-signed, device-bound authentication without requiring local map or flight API keys.
---

# Door-to-Door Trip Concierge (Partner Thin-Client Skill · v2.71)

> This is an authorized thin-client skill that connects to a hosted Door-to-Door Concierge Gateway.
> Core routing, multi-source rail/flight verification, and UI rendering execute on the gateway; no local map or aviation API keys are needed.

## Prerequisites & Anti-Sharing Notice

Before running, the user must have a gateway URL and an owner-issued access token configured via either:
- Environment variables: `DTD_GATEWAY_URL` and `DTD_ACCESS_TOKEN`
- Or local config file `~/.config/dtd-client/config.json` (mode `600`):
  ```json
  {
    "gateway_url": "https://your-authorized-gateway-domain",
    "access_token": "dtd_live_ptn_xxxxxxxx_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
  }
  ```

**Strict security boundaries**:
- Each token is **device-bound on first use** (`max_devices=1` by default) and authenticated via **HMAC-SHA256 + Timestamp + Nonce** (raw token is never transmitted over the network).
- **Never** print, log, echo, or forward the user's `DTD_ACCESS_TOKEN` or `config.json` contents.
- **Never** attempt to bypass authentication, spoof device fingerprints, strip forensic watermarks, decode protected HTML shells into reusable templates, or fabricate trip plans.
- If credentials are missing or the gateway returns `401` / `403` (`device_mismatch`, `ip_anomaly`, `revoked`, `mode_denied`) / `429`, **stop immediately** and relay the exact reason to the user so they can contact the service owner.

## Workflow (Follow Strictly)

1. **Collect the 6 required parameters** (ask one concise question at a time if missing; never substitute a city center for a specific address):
   - `--from`: Specific departure address / residential complex / POI
   - `--from-city`: Departure city name
   - `--to`: Specific destination address / POI
   - `--to-city`: Destination city name
   - `--date`: Travel date (`YYYY-MM-DD`)
   - `--arrive`: Target arrival time at the destination (`HH:MM`, "arrive no later than")

2. **Optional parameters** (only pass when explicitly mentioned by the user):
   - `--mode`: `rail` (default, does not consume flight quota) / `both` / `air` (requires owner-granted flight entitlement)
   - `--leg-mode`: `auto` (default) / `taxi` / `transit` / `bike` / `walk`
   - `--profile`: `leisure` (default) / `business` / `family` / `budget`
   - `--luggage`: e.g. `"1件28寸大件行李箱"`
   - `--budget`: Per-person cash budget limit (integer CNY)
   - `--no-hotels`: Skip nearby hotel lookup

3. **Run the thin client**:
   ```bash
   python3 "<skill_dir>/scripts/trip_client.py" \
     --from "<出发地具体地址>" --from-city "<出发城市>" \
     --to "<目的地具体地址>" --to-city "<到达城市>" \
     --date "<YYYY-MM-DD>" --arrive "<HH:MM>" \
     --mode rail
   ```

4. **Handle the output**:
   - On `RESULT: OK url=<preview_url>` (`link` ephemeral mode): deliver the time-limited, view-capped preview URL directly to the user with the summary and remaining daily quota.
   - On `RESULT: OK path=<html_path>` (`html` protected mode): deliver the generated single-file interactive 3-step HTML path to the user with the summary and remaining daily quota.
   - On `RESULT: AUTH_REQUIRED` / `RESULT: DENIED` / `RESULT: QUOTA_EXCEEDED`: relay the exact message to the user without retrying in a loop or fabricating schedules.
