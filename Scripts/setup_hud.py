import unreal

unreal.EditorAssetLibrary.make_directory("/Game/Racing")

factory = unreal.WidgetBlueprintFactory()
bp = unreal.AssetToolsHelpers.get_asset_tools().create_asset("WBP_RacerHUD", "/Game/Racing", unreal.WidgetBlueprint, factory)

if bp is not None:
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    unreal.EditorAssetLibrary.save_loaded_asset(bp)

ctrl_bp = unreal.load_asset("/Game/VehicleTemplate/Blueprints/BP_VehicleAdvPlayerController")
obj_type = unreal.BlueprintEditorLibrary.get_basic_type_by_name("object")
unreal.BlueprintEditorLibrary.add_member_variable(ctrl_bp, "HUDWidgetClass", obj_type)
unreal.BlueprintEditorLibrary.compile_blueprint(ctrl_bp)
unreal.EditorAssetLibrary.save_loaded_asset(ctrl_bp)

print("[HUD OK]")