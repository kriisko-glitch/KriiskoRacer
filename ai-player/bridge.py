# bridge.py - KriiskoRacer AI Bridge
# Runs as a standalone Python process alongside the game.
# GET /state -> reads from RC API + returns JSON
# POST /input -> injects keyboard/mouse via pyautogui

import threading
import time
import json
import requests
import pyautogui
from http.server import HTTPServer, BaseHTTPRequestHandler
import sys

# Server settings
BRIDGE_PORT = 18080
RC_PORTS_TO_TRY = [30010, 30000, 30030, 30031]
RC_API_BASE = "http://127.0.0.1:30010"  # updated by discover_rc_port()


def discover_rc_port():
    """Probe common RC API ports. Returns base URL of the first one that responds."""
    global RC_API_BASE
    for port in RC_PORTS_TO_TRY:
        try:
            r = requests.get(f"http://127.0.0.1:{port}/remote/info", timeout=1.0)
            if r.status_code == 200 and "HttpRoutes" in r.text:
                RC_API_BASE = f"http://127.0.0.1:{port}"
                print(f"[BRIDGE] RC API found on port {port}")
                return RC_API_BASE
        except Exception:
            pass
    print("[BRIDGE] WARNING: RC API not found on any known port. State will be zeroed.")
    return RC_API_BASE
GAME_MODE_PATH = "/Game/VehicleTemplate/Maps/Lvl_VehicleBasic.Lvl_VehicleBasic:PersistentLevel.BP_RacerGameMode_C_0"
# Fallback paths if custom game mode not available
FALLBACK_GAME_MODE_PATH = "/Game/VehicleTemplate/Maps/Lvl_VehicleBasic.Lvl_VehicleBasic:PersistentLevel.BP_VehicleAdvGameMode_C_0"
PAWN_PATHS = [
    # Dynamic instance (discovered 2026-04-04 session) — packaged games use non-zero instance numbers
    "/Game/VehicleTemplate/Maps/Lvl_VehicleBasic.Lvl_VehicleBasic:PersistentLevel.BP_VehicleAdvSportsCar_C_2147482452",
    "/Game/VehicleTemplate/Maps/Lvl_VehicleBasic.Lvl_VehicleBasic:PersistentLevel.BP_VehicleAdvOffroadCar_C_2147482452",
    # Legacy static paths (editor-only)
    "/Game/VehicleTemplate/Maps/Lvl_VehicleBasic.Lvl_VehicleBasic:PersistentLevel.BP_VehicleAdvOffroadCar_C_0",
    "/Game/VehicleTemplate/Maps/Lvl_VehicleBasic.Lvl_VehicleBasic:PersistentLevel.BP_VehicleAdvPawnBase_C_0",
    "/Game/VehicleTemplate/Maps/Lvl_VehicleBasic.Lvl_VehicleBasic:PersistentLevel.BP_VehicleAdvSportsCar_C_0",
]

_last_position = {"x": 0.0, "y": 0.0, "z": 0.0}
_last_position_time = 0.0
_custom_gm_available = None  # None=untested, True/False

# PyAutoGUI settings
pyautogui.FAILSAFE = False

# State maintained in memory (updated by background poller)
_game_state = {
    "speed_kmh": 0.0,
    "steering_angle": 0.0,
    "lap_time_s": 0.0,
    "best_lap_s": 0.0,
    "lap_number": 0,
    "wall_hit": False,
    "at_start_line": False,
    "position": {"x": 0.0, "y": 0.0, "z": 0.0}
}
_state_lock = threading.Lock()

# Input state tracking
_pressed_keys = set()
_input_lock = threading.Lock()
_pawn_path = None

def get_pawn_path():
    global _pawn_path
    if _pawn_path:
        return _pawn_path
    
    try:
        # Try to find the player pawn via GameplayStatics
        url = f"{RC_API_BASE}/remote/object/call"
        payload = {
            "objectPath": "/Script/Engine.Default__GameplayStatics",
            "functionName": "GetPlayerPawn",
            "parameters": {
                "WorldContextObject": "/Game/VehicleTemplate/Maps/Lvl_VehicleBasic",
                "PlayerIndex": 0
            },
            "generateTransaction": False
        }
        # RC API requires PUT for function calls (not POST)
        response = requests.put(url, json=payload, timeout=0.5)
        if response.status_code == 200:
            data = response.json()
            path = data.get("ReturnValue")
            if path and "PersistentLevel" in path:
                _pawn_path = path
                print(f"[BRIDGE] Found pawn via GetPlayerPawn: {path}")
                return _pawn_path
    except Exception:
        pass
    return None

def _rc_prop(obj_path, prop_name, timeout=0.2):
    """Read one property via RC API. Returns value or None."""
    try:
        r = requests.post(
            f"{RC_API_BASE}/remote/object/property",
            json={"objectPath": obj_path, "access": "READ_ACCESS", "property": prop_name},
            timeout=timeout,
        )
        if r.status_code == 200:
            return r.json().get(prop_name)
    except Exception:
        pass
    return None


def _rc_call(obj_path, fn_name, timeout=0.2):
    """Call a function via RC API. Returns result dict or None."""
    try:
        r = requests.put(
            f"{RC_API_BASE}/remote/object/call",
            json={"objectPath": obj_path, "functionName": fn_name},
            timeout=timeout,
        )
        if r.status_code == 200:
            return r.json()
    except Exception:
        pass
    return None


def _get_pawn_location_and_rotation():
    """Try known pawn paths to get actor location + rotation. Returns (pos, yaw) or (None, None)."""
    global _pawn_path
    # Try GetPlayerPawn first if no path cached
    if not _pawn_path:
        get_pawn_path()
    paths_to_try = ([_pawn_path] if _pawn_path else []) + PAWN_PATHS
    for path in paths_to_try:
        if not path:
            continue
        loc = _rc_call(path, "K2_GetActorLocation")
        if loc and "ReturnValue" in loc:
            _pawn_path = path
            rv = loc["ReturnValue"]
            pos = {"x": rv.get("X", 0.0), "y": rv.get("Y", 0.0), "z": rv.get("Z", 0.0)}
            rot_result = _rc_call(path, "K2_GetActorRotation")
            yaw = 0.0
            if rot_result and "ReturnValue" in rot_result:
                yaw = rot_result["ReturnValue"].get("Yaw", 0.0)
            return pos, yaw
    return None, None


def poll_state():
    global _game_state, _custom_gm_available, _last_position, _last_position_time
    while True:
        try:
            new_state = {}

            # --- Try custom game mode first ---
            if _custom_gm_available is not False:
                spd = _rc_prop(GAME_MODE_PATH, "CurrentSpeed_KMH")
                if spd is not None:
                    _custom_gm_available = True
                    new_state["speed_kmh"] = float(spd)
                    for rc_prop, sk in [
                        ("SteeringAngle", "steering_angle"),
                        ("LapTime", "lap_time_s"),
                        ("BestLapTime", "best_lap_s"),
                        ("LapNumber", "lap_number"),
                        ("bAtStartLine", "at_start_line"),
                        ("bWallHit", "wall_hit"),
                    ]:
                        v = _rc_prop(GAME_MODE_PATH, rc_prop)
                        if v is not None:
                            new_state[sk] = v
                else:
                    if _custom_gm_available is True:
                        print("[BRIDGE] Custom game mode gone - switching to fallback reads")
                    _custom_gm_available = False

            # --- Fallback: derive speed + steering from position/rotation delta ---
            if not new_state.get("speed_kmh"):
                pos, yaw = _get_pawn_location_and_rotation()
                if pos:
                    now = time.time()
                    dt = now - _last_position_time
                    if dt > 0 and _last_position_time > 0:
                        dx = pos["x"] - _last_position["x"]
                        dy = pos["y"] - _last_position["y"]
                        dist_cm = (dx**2 + dy**2) ** 0.5
                        speed_cms = dist_cm / dt
                        new_state["speed_kmh"] = speed_cms * 0.036  # cm/s -> km/h
                        # Derive steering from yaw change (degrees/sec)
                        if "steering_angle" not in new_state:
                            new_state["steering_angle"] = yaw
                        # Heuristic wall hit: W pressed but speed near zero and was moving
                        last_spd = _game_state.get("speed_kmh", 0.0)
                        if last_spd > 15 and new_state["speed_kmh"] < 2.0:
                            new_state["wall_hit"] = True
                    _last_position = pos
                    _last_position_time = now
                    new_state["position"] = pos

            # --- Always try to get position if not already set ---
            if "position" not in new_state:
                pos, yaw = _get_pawn_location_and_rotation()
                if pos:
                    new_state["position"] = pos
                    if "steering_angle" not in new_state:
                        new_state["steering_angle"] = yaw

            if new_state:
                with _state_lock:
                    _game_state.update(new_state)
            else:
                print("[BRIDGE] RC API unavailable - using last known state")

        except Exception as e:
            print(f"[BRIDGE] poll error: {e}")

        time.sleep(0.2)

def apply_input(data):
    with _input_lock:
        # Handle 'w' key
        if data.get("w"):
            if "w" not in _pressed_keys:
                pyautogui.keyDown("w")
                _pressed_keys.add("w")
        else:
            if "w" in _pressed_keys:
                pyautogui.keyUp("w")
                _pressed_keys.remove("w")
        
        # Handle 's' key
        if data.get("s"):
            if "s" not in _pressed_keys:
                pyautogui.keyDown("s")
                _pressed_keys.add("s")
        else:
            if "s" in _pressed_keys:
                pyautogui.keyUp("s")
                _pressed_keys.remove("s")
        
        # Handle mouse movement
        mouse_dx = data.get("mouse_dx", 0)
        if mouse_dx != 0:
            # Clamp to -20, 20
            mouse_dx = max(-20, min(20, mouse_dx))
            pyautogui.moveRel(mouse_dx, 0, duration=0.02)

class BridgeHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass # Suppress default HTTP server logs

    def do_GET(self):
        if self.path == "/state":
            self.send_response(200)
            self.send_header("Content-type", "application/json")
            self.end_headers()
            with _state_lock:
                self.wfile.write(json.dumps(_game_state).encode())
        elif self.path == "/health":
            self.send_response(200)
            self.send_header("Content-type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "ok"}).encode())
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        if self.path == "/input":
            try:
                content_length = int(self.headers["Content-Length"])
                post_data = self.rfile.read(content_length)
                data = json.loads(post_data)
                
                apply_input(data)
                
                self.send_response(200)
                self.send_header("Content-type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"ok": True}).encode())
            except Exception as e:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(str(e).encode())
        else:
            self.send_response(404)
            self.end_headers()

def main():
    discover_rc_port()
    print("[OK] Starting bridge on port " + str(BRIDGE_PORT))
    print("[OK] RC API target: " + RC_API_BASE)

    poller_thread = threading.Thread(target=poll_state, daemon=True)
    poller_thread.start()

    server = HTTPServer(("127.0.0.1", BRIDGE_PORT), BridgeHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("[INFO] Shutting down...")
        # Release all keys
        with _input_lock:
            for key in list(_pressed_keys):
                pyautogui.keyUp(key)
                _pressed_keys.remove(key)
        print("[OK] All keys released. Bye!")
        sys.exit(0)

if __name__ == "__main__":
    main()
