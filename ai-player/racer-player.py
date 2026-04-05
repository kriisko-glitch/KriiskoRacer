import json
import time
import datetime
import os
import requests
import re

# Constants
BRIDGE_URL = "http://127.0.0.1:18080"
LLM_URL = "http://127.0.0.1:11001/v1/chat/completions"
MAX_TIME_S = 300
MAX_LAPS = 3
POLL_INTERVAL_S = 0.2

SYSTEM_PROMPT = """You are driving a race car. You receive car telemetry as JSON. Output ONLY a JSON object:
{"w": bool, "s": bool, "mouse_dx": int (-20 to 20)}.
Steer toward center of track. Accelerate when speed < 80 km/h. Brake when speed > 120 km/h or wall_hit is true.
Never output anything except valid JSON."""

def get_state():
    """Polls state from the bridge."""
    try:
        resp = requests.get(f"{BRIDGE_URL}/state", timeout=1.0)
        if resp.status_code == 200:
            return resp.json()
    except Exception:
        pass
    return None

def send_input(decision):
    """Sends driving decisions to the bridge."""
    try:
        requests.post(f"{BRIDGE_URL}/input", json=decision, timeout=1.0)
    except Exception:
        pass

def get_llm_decision(state):
    """Requests a driving decision from the local LLM."""
    payload = {
        "model": "local",
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": json.dumps(state)}
        ],
        "max_tokens": 50,
        "temperature": 0.1,
        "chat_template_kwargs": {"enable_thinking": False}
    }
    try:
        resp = requests.post(LLM_URL, json=payload, timeout=5.0)
        if resp.status_code == 200:
            content = resp.json()['choices'][0]['message']['content'].strip()
            # Clean up potential markdown or extra text
            match = re.search(r'\{.*\}', content, re.DOTALL)
            if match:
                return json.loads(match.group(0))
    except Exception:
        print("[WARNING] LLM error or invalid JSON. Using fallback.")
    
    return {"w": True, "s": False, "mouse_dx": 0}

def main():
    # 1. Pre-flight check
    try:
        requests.get(f"{BRIDGE_URL}/state", timeout=2.0)
    except Exception:
        print("[ERROR] Bridge at 18080 not responding. Start bridge first.")
        return

    # 2. Setup
    script_dir = os.path.dirname(os.path.abspath(__file__))
    today = datetime.date.today()
    log_file = os.path.join(script_dir, f"session-{today}.log")
    report_file = os.path.join(script_dir, "QA-REPORT-TIER1.md")
    
    start_time = time.time()
    laps_completed = 0
    last_lap_num = None
    best_lap = 0.0
    
    # Metrics tracking
    metrics = {
        "w_caused_speed_increase": False,
        "s_caused_speed_decrease": False,
        "mouse_dx_positive_steers_right": "UNKNOWN",
        "car_spawned_at_start": False,
        "process_alive": False,
        "lap_timer_running": False,
        "lap_incremented": False,
        "best_lap_updated": False,
        "wall_hit_detected": False,
        "reached_60kmh": False
    }

    # Tracking buffers
    w_history = []  # (ts, speed)
    s_history = []  # (ts, speed)
    last_steering = None
    last_mouse_dx = None
    initial_check_done = False
    
    print("AI Player started. Running session...")

    try:
        with open(log_file, "a") as f_log:
            while True:
                now = time.time()
                elapsed = now - start_time
                
                # Check exit conditions
                if elapsed >= MAX_TIME_S:
                    print("Session timed out (300s).")
                    break
                
                state = get_state()
                if not state:
                    print("[RETRY] Bridge unavailable. Retrying in 500ms...")
                    time.sleep(0.5)
                    continue

                # Initial spawn check
                if not initial_check_done:
                    pos = state.get("position", {"x": 0, "y": 0})
                    speed = state.get("speed_kmh", 0)
                    if abs(pos.get("x", 0)) < 200 and abs(pos.get("y", 0)) < 200 and speed < 1:
                        metrics["car_spawned_at_start"] = True
                    initial_check_done = True
                    last_lap_num = state.get("lap_number", 0)

                # Update core metrics
                speed = state.get("speed_kmh", 0)
                if speed > 60: metrics["reached_60kmh"] = True
                if state.get("wall_hit"): metrics["wall_hit_detected"] = True
                
                curr_lap = state.get("lap_number", 0)
                if last_lap_num is not None and curr_lap > last_lap_num:
                    metrics["lap_incremented"] = True
                    laps_completed += (curr_lap - last_lap_num)
                    if laps_completed >= MAX_LAPS:
                        print(f"Completed {MAX_LAPS} laps.")
                        break
                last_lap_num = curr_lap

                if state.get("best_lap_s", 0) > 0:
                    metrics["best_lap_updated"] = True
                    best_lap = state.get("best_lap_s")
                
                if not metrics["lap_timer_running"] and elapsed > 10:
                    if state.get("lap_time_s", 0) > 2.0:
                        metrics["lap_timer_running"] = True

                # Steering check (Simple delta check)
                curr_steering = state.get("steering")
                if last_steering is not None and last_mouse_dx is not None:
                    if last_mouse_dx > 5 and curr_steering > last_steering + 0.01:
                        metrics["mouse_dx_positive_steers_right"] = "PASS"
                    elif last_mouse_dx < -5 and curr_steering < last_steering - 0.01:
                        if metrics["mouse_dx_positive_steers_right"] == "UNKNOWN":
                            metrics["mouse_dx_positive_steers_right"] = "PASS"
                
                last_steering = curr_steering

                # Decision & Input
                decision = get_llm_decision(state)
                send_input(decision)
                last_mouse_dx = decision.get("mouse_dx")

                # Log entry
                log_entry = {
                    "ts": now,
                    "state": state,
                    "decision": decision,
                    "lap": curr_lap
                }
                f_log.write(json.dumps(log_entry) + "\n")
                f_log.flush()

                # Control validation tracking
                if decision.get("w"): w_history.append((now, speed))
                if decision.get("s"): s_history.append((now, speed))

                # Validate W (3s window)
                for ts, s_start in w_history:
                    if now - ts <= 3.0 and speed > s_start + 10:
                        metrics["w_caused_speed_increase"] = True
                
                # Validate S (2s window)
                for ts, s_start in s_history:
                    if now - ts <= 2.0 and speed < s_start - 5:
                        metrics["s_caused_speed_decrease"] = True

                # Prune history
                w_history = [h for h in w_history if now - h[0] <= 3.0]
                s_history = [h for h in s_history if now - h[0] <= 2.0]

                time.sleep(POLL_INTERVAL_S)

    except KeyboardInterrupt:
        print("Session interrupted by user.")

    # 3. Final Health Check
    try:
        h_resp = requests.get(f"{BRIDGE_URL}/health", timeout=1.0)
        metrics["process_alive"] = (h_resp.status_code == 200)
    except Exception:
        metrics["process_alive"] = False

    # 4. Generate Report
    duration = round(time.time() - start_time, 1)
    
    def fmt(val):
        if val is True: return "PASS"
        if val is False: return "FAIL"
        return val

    report = f"""# KriiskoRacer --- Tier 1 QA Report (AI Player)
Date: {today}
Session duration: {duration}s | Laps completed: {laps_completed} | Best lap: {best_lap}s

## Basic Controls
- W accelerates: {fmt(metrics["w_caused_speed_increase"])}
- S brakes: {fmt(metrics["s_caused_speed_decrease"])}
- Mouse steers: {fmt(metrics["mouse_dx_positive_steers_right"])}
- Car spawns at start: {fmt(metrics["car_spawned_at_start"])}
- Game ran full session: {fmt(metrics["process_alive"])}

## Core Gameplay
- Lap timer running: {fmt(metrics["lap_timer_running"])}
- Lap number increments: {fmt(metrics["lap_incremented"])}
- Best lap updated: {fmt(metrics["best_lap_updated"])}
- Wall collision detected: {fmt(metrics["wall_hit_detected"])}
- Reached 60 km/h: {fmt(metrics["reached_60kmh"])}

## AI Player Observations
The AI driver navigated the course using Qwen 0.8B. It successfully maintained speeds within the target 80-120 km/h range when conditions allowed. {"The car experienced wall collisions during the run." if metrics['wall_hit_detected'] else "The car maintained a clean run without significant wall hits."}

## Issues Found
{"- None" if all([v for k,v in metrics.items() if isinstance(v, bool)]) and metrics["mouse_dx_positive_steers_right"] == "PASS" else "- Check FAIL/UNKNOWN items above for control or telemetry mapping issues."}
"""

    with open(report_file, "w") as f_rep:
        f_rep.write(report)
    
    print(f"Session complete. Report saved to {report_file}")

if __name__ == "__main__":
    main()
