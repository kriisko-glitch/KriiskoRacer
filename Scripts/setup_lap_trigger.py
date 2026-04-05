import unreal

bp = unreal.load_asset("/Game/VehicleTemplate/Blueprints/BP_VehicleAdvGameMode")

float_type = unreal.BlueprintEditorLibrary.get_basic_type_by_name("float")
bool_type = unreal.BlueprintEditorLibrary.get_basic_type_by_name("bool")
int_type = unreal.BlueprintEditorLibrary.get_basic_type_by_name("int")

unreal.BlueprintEditorLibrary.add_member_variable(bp, "LapTimeSeconds", float_type)
unreal.BlueprintEditorLibrary.add_member_variable(bp, "BestLapSeconds", float_type)
unreal.BlueprintEditorLibrary.add_member_variable(bp, "IsLapRunning", bool_type)
unreal.BlueprintEditorLibrary.add_member_variable(bp, "LapNumber", int_type)

unreal.BlueprintEditorLibrary.compile_blueprint(bp)
unreal.EditorAssetLibrary.save_loaded_asset(bp)

trigger_class = unreal.load_class(None, "/Script/Engine.TriggerBox")
trigger = unreal.EditorLevelLibrary.spawn_actor_from_class(trigger_class, unreal.Vector(0, 0, 100))
trigger.set_actor_name("StartFinishTrigger")

print("[LAP TRIGGER OK]")