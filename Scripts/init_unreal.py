import unreal
asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
factory = unreal.BlueprintFactory()
parent_class = unreal.load_class(None, "/Game/VehicleTemplate/Blueprints/BP_VehicleAdvGameMode.BP_VehicleAdvGameMode_C")
factory.set_editor_property("parent_class", parent_class)

unreal.EditorAssetLibrary.make_directory("/Game/KriiskoRacer/Blueprints")

if unreal.EditorAssetLibrary.does_asset_exist("/Game/KriiskoRacer/Blueprints/BP_RacerGameMode"):
    unreal.EditorAssetLibrary.delete_asset("/Game/KriiskoRacer/Blueprints/BP_RacerGameMode")

blueprint = asset_tools.create_asset("BP_RacerGameMode", "/Game/KriiskoRacer/Blueprints", unreal.Blueprint, factory)

pin_type_float = unreal.BlueprintEditorLibrary.get_basic_type_by_name("float")
pin_type_int = unreal.BlueprintEditorLibrary.get_basic_type_by_name("int")
pin_type_bool = unreal.BlueprintEditorLibrary.get_basic_type_by_name("bool")

unreal.BlueprintEditorLibrary.add_member_variable(blueprint, "CurrentSpeed_KMH", pin_type_float)
unreal.BlueprintEditorLibrary.add_member_variable(blueprint, "SteeringAngle", pin_type_float)
unreal.BlueprintEditorLibrary.add_member_variable(blueprint, "LapTime", pin_type_float)
unreal.BlueprintEditorLibrary.add_member_variable(blueprint, "BestLapTime", pin_type_float)
unreal.BlueprintEditorLibrary.add_member_variable(blueprint, "LapNumber", pin_type_int)
unreal.BlueprintEditorLibrary.add_member_variable(blueprint, "bAtStartLine", pin_type_bool)
unreal.BlueprintEditorLibrary.add_member_variable(blueprint, "bWallHit", pin_type_bool)

unreal.BlueprintEditorLibrary.compile_blueprint(blueprint)
unreal.EditorAssetLibrary.save_loaded_asset(blueprint)

print("[OK]")
