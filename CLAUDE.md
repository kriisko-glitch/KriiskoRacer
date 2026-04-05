# KriiskoRacer — Project Context

## Project
- **Name**: KriiskoRacer
- **Type**: UE5 single-player lap racing game
- **Engine**: Unreal Engine 5.6
- **Template base**: TP_VehicleAdvBP (Chaos Vehicles, Blueprint-only)
- **Status**: In development

## Paths
- **Project root**: `D:\Games\KriiskoRacer\`
- **Content**: `D:\Games\KriiskoRacer\Content\VehicleTemplate\`
- **Maps**: `/Game/VehicleTemplate/Maps/Lvl_VehicleBasic`
- **Blueprints**: `/Game/VehicleTemplate/Blueprints/`
- **Python scripts**: `D:\Games\KriiskoRacer\Scripts\`
- **AI Player**: `D:\Games\KriiskoRacer\ai-player\`
- **Packaged output**: `D:\Games\KriiskoRacer\Packaged\Windows\`

## UE5 RC API
- **Port**: 30010 (actual RC HTTP API — confirmed)
- **Web Interface**: Port 30031 (WebInterfaceHttpServerPort)
- **Base URL**: `http://127.0.0.1:30010`

## HTTP Debug Bridge (game state API)
- **State GET**: `http://127.0.0.1:18080/state`
- **Input POST**: `http://127.0.0.1:18080/input`
- **Script**: `D:\Games\KriiskoRacer\ai-player\bridge.py`

## Vehicle Assets
- **OffroadCar**: `/Game/VehicleTemplate/Blueprints/OffroadCar/BP_VehicleAdvOffroadCar`
- **SportsCar**: `/Game/VehicleTemplate/Blueprints/SportsCar/BP_VehicleAdvSportsCar`
- **Game Mode**: `/Game/VehicleTemplate/Blueprints/BP_VehicleAdvGameMode`
- **Player Controller**: `/Game/VehicleTemplate/Blueprints/BP_VehicleAdvPlayerController`
- **Base Pawn**: `/Game/VehicleTemplate/Blueprints/BP_VehicleAdvPawnBase`

## Controls (spec)
| Input | Action |
|-------|--------|
| W | Accelerate forward |
| S | Brake / reverse |
| Mouse left/right | Steer |
| ESC | Pause / menu |

## Features to Build
- [x] Working vehicle (from template)
- [ ] Lap timer (start line trigger, counter, best lap)
- [ ] HUD (speed km/h, lap time, best lap)
- [ ] Main menu (Play, Settings, Quit)
- [ ] Settings screen (resolution, audio volume)
- [ ] Car selection (OffroadCar vs SportsCar)
- [ ] Pause menu (ESC)
- [ ] HTTP bridge at port 18080

## Notes
- BP-only project — no C++ source
- IMC_Vehicle_MouseLook already wired for mouse steering
- IMC_Vehicle_Default has W/S/space for throttle/brake/handbrake
- RC API port 30031 (30030 reserved for ShootingRange)
