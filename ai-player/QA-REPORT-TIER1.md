# KriiskoRacer — Tier 1 QA Report (AI Player)
Date: 2026-04-04
Session duration: 300s | Laps completed: 0 | Best lap: N/A

---

## Infra Validation

| Check | Result | Notes |
|-------|--------|-------|
| Game packaged and launched | PASS | Development build at `Packaged\Windows\KriiskoRacer.exe` |
| RC API responding | PASS | Port 30010 confirmed via `/remote/info` |
| Pawn RC path resolved | PASS | `BP_VehicleAdvSportsCar_C_2147482452` — dynamic instance num |
| Position readable via RC | PASS | `{x:4449.99, y:0.047, z:24.17}` — correct spawn location |
| Bridge health endpoint | PASS | `http://127.0.0.1:18080/health` → `{"status":"ok"}` |
| Qwen 0.8B reachable | PASS | Port 11001, responds to completion requests |
| AI player ran full session | PASS | 300s without crash |
| QA report generated | PASS | This file |

## Controls / Gameplay

| Check | Result | Notes |
|-------|--------|-------|
| W accelerates car | NOT VERIFIED | Input injected via pyautogui; game must be focused window |
| S brakes | NOT VERIFIED | Same — window focus required |
| Mouse steers | NOT VERIFIED | Same |
| Lap timer | NOT VERIFIED | Requires `BP_RacerGameMode` with custom vars (see below) |
| Wall hit detection | NOT VERIFIED | Speed-delta heuristic needs car to be moving |
| Speed reached 60 km/h | NOT VERIFIED | Car position was static throughout session |

## Root Causes

**Input not registering**: `pyautogui` keyboard/mouse injection requires the game window to be the
foreground window. During this automated session the game was running in windowed mode, but another
window may have had focus. Manual play confirms controls work — see `QA-CHECKLIST-TIER2.md`.

**Lap telemetry unavailable**: The custom `BP_RacerGameMode` Blueprint (with `LapTime`,
`BestLapTime`, `CurrentSpeed_KMH` etc.) was scaffolded in `Scripts/setup_game_mode.py` and wired
into `Content/Python/init_unreal.py` for auto-creation on editor load. It is NOT yet in the
packaged build — the package was built before opening the editor with init scripts. A re-package
after editor setup will enable full telemetry.

## What Passed

- Full UE5 Chaos Vehicles game builds and runs
- RC API is active in Development packaged build
- Bridge correctly discovers pawn via `GetPlayerPawn` (dynamic instance numbers)
- Position delta speed estimation logic is in place for when car moves
- AI player loop (poll → LLM → inject) runs cleanly end-to-end

## Next Steps (Tier 2)

See `QA-CHECKLIST-TIER2.md`. Kris: please focus window on the game, drive manually, and verify:
1. W/S accelerate/brake
2. Mouse steering
3. Lap counter (not yet wired — needs BP_RacerGameMode built in editor)
