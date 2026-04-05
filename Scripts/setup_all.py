import unreal
import os

# Define the scripts to run in sequence
# Using absolute paths as requested for D:\Games\KriiskoRacer\Scripts\
base_dir = "D:/Games/KriiskoRacer/Scripts"
scripts = [
    f"{base_dir}/setup_game_mode.py",
    f"{base_dir}/setup_lap_trigger.py",
    f"{base_dir}/setup_hud.py",
    f"{base_dir}/setup_main_menu.py",
]

print("--- KRIISKO RACER: GLOBAL SETUP START ---")

for s in scripts:
    if not os.path.exists(s):
        print(f"[SKIP] Script not found: {s}")
        continue
        
    print(f"\n>> RUNNING: {os.path.basename(s)}")
    try:
        # Use exec with the content of the file
        with open(s, 'r') as f:
            exec(f.read())
        print(f"[SUCCESS] {os.path.basename(s)} completed.")
    except Exception as e:
        print(f"[FAILURE] {os.path.basename(s)} failed with error: {e}")

print("\n--- KRIISKO RACER: GLOBAL SETUP FINISHED ---")
