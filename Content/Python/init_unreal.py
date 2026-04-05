"""
KriiskoRacer -- init_unreal.py
Auto-runs when UE5 editor starts with this project.
Creates all required Blueprint assets for the racing game.
"""
import unreal
import os

SCRIPTS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "Scripts")

scripts = [
    os.path.join(SCRIPTS_DIR, "setup_game_mode.py"),
    os.path.join(SCRIPTS_DIR, "setup_lap_trigger.py"),
    os.path.join(SCRIPTS_DIR, "setup_hud.py"),
    os.path.join(SCRIPTS_DIR, "setup_main_menu.py"),
]

print("[KriiskoRacer] Running Blueprint setup scripts...")
for script_path in scripts:
    if os.path.exists(script_path):
        try:
            exec(open(script_path).read())
            print(f"[KriiskoRacer] [OK] {os.path.basename(script_path)}")
        except Exception as e:
            print(f"[KriiskoRacer] [FAIL] {os.path.basename(script_path)}: {e}")
    else:
        print(f"[KriiskoRacer] [SKIP] {script_path} not found")

print("[KriiskoRacer] Blueprint setup complete.")
