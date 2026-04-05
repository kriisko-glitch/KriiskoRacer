import unreal

factory = unreal.WidgetBlueprintFactory()
bp = unreal.AssetToolsHelpers.get_asset_tools().create_asset("WBP_CarSelect", "/Game/Racing", unreal.WidgetBlueprint, factory)

if bp is not None:
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    unreal.EditorAssetLibrary.save_loaded_asset(bp)

gm_path = "/Game/VehicleTemplate/Blueprints/BP_VehicleAdvGameMode"
gm_bp = unreal.load_asset(gm_path)

if gm_bp is not None:
    unreal.BlueprintEditorLibrary.add_member_variable(gm_bp, "SelectedCarClass", unreal.BlueprintEditorLibrary.get_basic_type_by_name("string"))
    unreal.BlueprintEditorLibrary.compile_blueprint(gm_bp)
    unreal.EditorAssetLibrary.save_loaded_asset(gm_bp)

print("[CAR SELECT OK]")