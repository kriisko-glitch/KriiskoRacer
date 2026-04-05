# RACE-003 Blockers

## TASK 2a — Lap Trigger setup_lap_trigger.py
**Status: PARTIALLY COMPLETE**
- Qwen attempt 1: FAIL — add_member_variable args in wrong order
- Qwen attempt 2: FAIL — `set_actor_name` doesn't exist on TriggerBox (should be `set_actor_label`)
- **What ran successfully**: BP_VehicleAdvGameMode got LapTimeSeconds/BestLapSeconds/IsLapRunning/LapNumber variables added + compiled. TriggerBox spawned at (0,0,100).
- **What did NOT run**: Actor label assignment failed at line 19.
- Fix needed: replace `trigger.set_actor_name(...)` with `trigger.set_actor_label("StartFinishTrigger")`
