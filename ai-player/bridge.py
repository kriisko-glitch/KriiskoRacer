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
RC_API_BASE = "http://127.0.0.1:30031"
GAME_MODE_PATH = "/Game/VehicleTemplate/Maps/Lvl_VehicleBasic.Lvl_VehicleBasic:PersistentLevel.BP_RacerGameMode_C_0"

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
                "WorldContextObject": GAME_MODE_PATH,
                "PlayerIndex": 0
            },
            "generateTransaction": False
        }
        response = requests.post(url, json=payload, timeout=0.5)
        if response.status_code == 200:
            data = response.json()
            _pawn_path = data.get("ReturnValue")
            return _pawn_path
    except Exception:
        pass
    return None

def poll_state():
    global _game_state
    while True:
        try:
            new_state = {}
            
            # Read properties from GameMode
            props = [
                ("CurrentSpeed_KMH", "speed_kmh"),
                ("SteeringAngle", "steering_angle"),
                ("LapTime", "lap_time_s"),
                ("BestLapTime", "best_lap_s"),
                ("LapNumber", "lap_number"),
                ("bAtStartLine", "at_start_line"),
                ("bWallHit", "wall_hit")
            ]
            
            url = f"{RC_API_BASE}/remote/object/property"
            for prop_name, state_key in props:
                payload = {
                    "objectPath": GAME_MODE_PATH,
                    "access": "READ_ACCESS",
                    "property": prop_name
                }
                response = requests.post(url, json=payload, timeout=0.2)
                if response.status_code == 200:
                    data = response.json()
                    new_state[state_key] = data.get(prop_name, 0.0)
                else:
                    raise Exception(f"Failed to read {prop_name}")

            # Read position from Pawn
            pawn_path = get_pawn_path()
            if pawn_path:
                url_call = f"{RC_API_BASE}/remote/object/call"
                payload_pos = {
                    "objectPath": pawn_path,
                    "functionName": "K2_GetActorLocation",
                    "generateTransaction": False
                }
                response_pos = requests.post(url_call, json=payload_pos, timeout=0.2)
                if response_pos.status_code == 200:
                    pos_data = response_pos.json().get("ReturnValue", {})
                    new_state["position"] = {
                        "x": pos_data.get("X", 0.0),
                        "y": pos_data.get("Y", 0.0),
                        "z": pos_data.get("Z", 0.0)
                    }
                else:
                    # Fallback to 0,0,0 if call fails
                    new_state["position"] = {"x": 0.0, "y": 0.0, "z": 0.0}
            else:
                new_state["position"] = {"x": 0.0, "y": 0.0, "z": 0.0}

            with _state_lock:
                _game_state.update(new_state)

        except Exception:
            print("[BRIDGE] RC API unavailable - using last known state")
        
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
