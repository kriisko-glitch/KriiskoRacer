# KriiskoRacer — Tier 2 QA Checklist (Human Player)
Instructions: Launch `D:\Games\KriiskoRacer\Packaged\Windows\KriiskoRacer.exe`
Play for ~10 minutes. Check each item.

---

## Menus & UI
- [ ] Main menu loads on launch (Play / Settings / Quit visible)
- [ ] Settings screen opens and closes without crash
- [ ] Resolution dropdown shows options and applies change
- [ ] Audio volume slider moves and affects volume
- [ ] Car selection screen shows at least 2 cars
- [ ] Selecting a different car changes what spawns on track
- [ ] ESC during race opens pause menu
- [ ] Resume from pause menu works

## Controls (feel)
- [ ] W moves car forward (feels responsive)
- [ ] S brakes and reverses
- [ ] Mouse steering feels natural (not too sensitive / too loose)
- [ ] Car recovers from wall hit (doesn't get permanently stuck)

## HUD & Gameplay
- [ ] Speed displayed on HUD updates as you drive
- [ ] Lap timer starts when you cross start line
- [ ] Lap timer stops and best lap updates on completing a lap
- [ ] Hitting a wall visibly stops / slows the car
- [ ] Track has clear boundaries (walls, barriers, or paint)

## Issues the AI flagged -- verify these:
- **Lap telemetry**: BP_RacerGameMode was not built. lap_time_s returns 0. Speed is derived from
  position delta (bridge fallback). Verify HUD shows non-zero speed while driving.
  Fix: Open editor -> run Scripts/init_unreal.py via RC API -> repackage.
- **Input injection**: Win32 PostMessage replaces pyautogui. UE5 Enhanced Input may ignore
  WM_KEYDOWN window messages. Verify the car actually moves when W is pressed by the AI player.
  If not: game likely needs raw input; manual play is still possible.
- Any issues AI MISSED that you found? [fill in]

---

## Overall verdict
- [ ] Shippable (minor polish needed)
- [ ] Needs fixes before ship (list below)
- [ ] Broken — needs rework

**Notes:**

