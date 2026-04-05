import unreal

# 1. Create directory /Game/Racing
unreal.EditorAssetLibrary.make_directory("/Game/Racing")

# 2. Create a Widget Blueprint at /Game/Racing/WBP_PauseMenu
factory = unreal.WidgetBlueprintFactory()
bp = unreal.AssetToolsHelpers.get_asset_tools().create_asset("WBP_PauseMenu", "/Game/Racing", unreal.WidgetBlueprint, factory)

# 3. Compile and save the Widget Blueprint if successful
if bp is not None:
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    unreal.EditorAssetLibrary.save_loaded_asset(bp)

# 4. Load /Game/VehicleTemplate/Blueprints/BP_VehicleAdvPlayerController
ctrl_bp = unreal.load_asset("/Game/VehicleTemplate/Blueprints/BP_VehicleAdvPlayerController")

# 5. Add bool variable bPauseMenuVisible
bool_type = unreal.BlueprintEditorLibrary.get_basic_type_by_name("bool")
if ctrl_bp is not None:
    unreal.BlueprintEditorLibrary.add_member_variable(ctrl_bp, "bPauseMenuVisible", bool_type)
    # 6. Compile and save ctrl_bp
    unreal.BlueprintEditorLibrary.compile_blueprint(ctrl_bp)
    unreal.EditorAssetLibrary.save_loaded_asset(ctrl_bp)

# 7. Print [PAUSE OK]
print("[PAUSE OK]")