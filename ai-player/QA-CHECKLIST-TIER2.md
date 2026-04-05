# KriiskoRacer — Tier 2 QA Checklist (Manual / Kris)
Last updated: RACE-003 (2026-04-05)
Instructions: Launch `Packaged\Windows\KriiskoRacer.exe` — play ~5 minutes — fill in each item.

---

## Controls (RACE-003 primary concern)
- [ ] W moves car forward (feels responsive)
- [ ] S brakes and reverses
- [ ] Mouse steering works (car turns left/right)
- [ ] Car can reach 60+ km/h on a straight
- [ ] Car recovers after hitting a wall (not permanently stuck)

## HUD & Gameplay
- [ ] Speed number visible on HUD and changes while driving
- [ ] Lap timer visible on HUD and counts up
- [ ] Lap number increments when crossing the start/finish zone
- [ ] Best lap updates after completing first lap

## Menus (widgets created in RACE-003 — logic NOT yet wired)
- [ ] Race level loads correctly on launch (main menu may be missing — OK for now)
- [ ] ESC key opens a pause menu (bPauseMenuVisible added, but binding not yet wired — EXPECTED FAIL)
- [ ] Car select screen accessible (widget exists, not connected to spawn yet — EXPECTED FAIL)

---

## Critical Issues Found in RACE-003

| Issue | Severity | Status |
|-------|----------|--------|
| Bridge telemetry returns 0 in packaged build | HIGH | RACE-004 required — RC API not in packaged game |
| Main menu / pause / car select not wired (widgets exist only) | MEDIUM | RACE-004 |
| TriggerBox spawned but not labeled (set_actor_name failed) | LOW | cosmetic |
| Lap trigger OnOverlap not bound (Qwen only created variables) | MEDIUM | RACE-004 |

## What RACE-003 Confirmed Working
- Win32 HWND input injection: CONFIRMED (car moves and crashes per visual observation)
- bridge.py /state and /input: CONFIRMED
- Qwen 0.8B decision loop: CONFIRMED (300s session, 447 log entries)
- Packaging: CONFIRMED (full Development build, 241MB pak)
- WBP_RacerHUD, WBP_MainMenu, WBP_PauseMenu, WBP_CarSelect: CREATED (not wired)
- BP_VehicleAdvGameMode: LapTimeSeconds, BestLapSeconds, IsLapRunning, LapNumber ADDED
- BP_VehicleAdvPlayerController: HUDWidgetClass, bPauseMenuVisible ADDED
- BP_VehicleAdvGameMode: SelectedCarClass ADDED
- BP_RacerGameMode: created with all telemetry variables

---

## Overall verdict
- [ ] Shippable
- [x] Needs fixes before ship — RACE-004 required (bridge telemetry + menu wiring)
- [ ] Broken — needs rework

**Notes from Kris:** [fill in after manual play]
