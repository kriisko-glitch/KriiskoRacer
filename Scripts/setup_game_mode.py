import unreal

# 1. Ensure the target directory exists
unreal.EditorAssetLibrary.make_directory("/Game/KriiskoRacer/Blueprints")

# 2. Define the asset tools and factory
asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
factory = unreal.BlueprintFactory()

# Parent class: BP_VehicleAdvGameMode (from the vehicle template)
parent_path = "/Game/VehicleTemplate/Blueprints/BP_VehicleAdvGameMode"
parent_class = unreal.load_class(None, parent_path + ".BP_VehicleAdvGameMode_C")

if not parent_class:
    print(f"[ERROR] Could not load parent class at {parent_path}")
else:
    factory.set_editor_property("parent_class", parent_class)

    # 3. Create the BP_RacerGameMode asset
    asset_name = "BP_RacerGameMode"
    package_path = "/Game/KriiskoRacer/Blueprints"
    
    # Delete if already exists to ensure fresh setup
    if unreal.EditorAssetLibrary.does_asset_exist(f"{package_path}/{asset_name}"):
        unreal.EditorAssetLibrary.delete_asset(f"{package_path}/{asset_name}")

    blueprint = asset_tools.create_asset(asset_name, package_path, unreal.Blueprint, factory)

    if blueprint:
        # 4. Add variables
        variables = [
            ("LapTime", "float"),
            ("BestLapTime", "float"),
            ("LapNumber", "int"),
            ("bAtStartLine", "bool"),
            ("bWallHit", "bool"),
            ("CurrentSpeed_KMH", "float"),
            ("SteeringAngle", "float")
        ]

        for name, type_name in variables:
            # Get the basic pin type for the variable
            pin_type = unreal.BlueprintEditorLibrary.get_basic_type_by_name(type_name)
            
            # Add the variable to the blueprint
            unreal.BlueprintEditorLibrary.add_member_variable(blueprint, name, pin_type)
            print(f"[OK] Added variable: {name} ({type_name})")

        # 5. Compile and Save the Blueprint
        unreal.BlueprintEditorLibrary.compile_blueprint(blueprint)
        unreal.EditorAssetLibrary.save_loaded_asset(blueprint)
        print(f"[OK] Created and saved {asset_name}")

        # 6. Set as default game mode in Project Settings
        game_maps_settings = unreal.get_default_object(unreal.GameMapsSettings)
        game_maps_settings.set_editor_property("global_default_game_mode", unreal.SoftClassPath(f"{package_path}/{asset_name}.{asset_name}_C"))
        print(f"[OK] Set {asset_name} as the global default game mode.")
    else:
        print(f"[ERROR] Failed to create {asset_name}")
