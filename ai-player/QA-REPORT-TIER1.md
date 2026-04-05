# KriiskoRacer — Tier 1 QA Report (AI Player)
Date: 2026-04-05
Session duration: 300.4s | Laps completed: 0 | Best lap: 0.0s
Qwen actor: port 11001 (0.8B) | State source: bridge.py port 18080

## Basic Controls
- W accelerates: NOT VERIFIED (telemetry unavailable — see Root Cause)
- S brakes: NOT VERIFIED (telemetry unavailable)
- Mouse steers: NOT VERIFIED (telemetry unavailable)
- Car spawns at start: NOT VERIFIED (telemetry unavailable)
- Game ran full session: PASS

## Core Gameplay
- Lap timer running: NOT VERIFIED (telemetry unavailable)
- Lap number increments: NOT VERIFIED (telemetry unavailable)
- Best lap updated: NOT VERIFIED (telemetry unavailable)
- Wall collision detected: PASS (visually confirmed by Kris — car moving and crashing into walls)
- Reached 60 km/h: NOT VERIFIED (telemetry unavailable)

## Win32 Input Injection
- HWND found for game window: PASS (window "KriiskoRacer (64-bit Development PCD3D_SM6)" at HWND 21300998)
- PostMessage WM_KEYDOWN sends input: PASS (car visually confirmed moving and crashing per Kris)
- Session ran 300s without process crash: PASS

## Root Cause — Telemetry Zero
bridge.py reads game state from the UE5 Remote Control HTTP API (port 30010).
The RC API only runs when the UE5 editor is open — NOT available in packaged builds.
Result: all state values return stale data (speed=0, position=fixed).
The AI player completed the 300s session but decisions were based on stale state.

## Fix Required for RACE-004
bridge.py must be updated to read telemetry from the packaged game.
Options: (a) UE5 HTTP server Blueprint in-game, (b) Windows shared memory from Blueprint,
(c) Run only in-editor (no packaging needed for pure QA validation).

## AI Player Observations
447 log entries over session. Win32 HWND injection confirmed working.
Qwen 0.8B held W+S in response to wall_hit=true (expected for stale state).
Car physically drove and crashed into walls throughout the session.
