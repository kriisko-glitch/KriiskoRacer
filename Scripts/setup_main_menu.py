import unreal

def main():
    directory_path = "/Game/Racing/MainMenu"
    unreal.EditorAssetLibrary.make_directory(directory_path)

    widget_path = "/Game/Racing/MainMenu/WBP_MainMenu"
    widget_bp = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        "WBP_MainMenu",
        directory_path,
        unreal.WidgetBlueprint,
        unreal.WidgetBlueprintFactory()
    )

    if widget_bp:
        unreal.BlueprintEditorLibrary.compile_blueprint(widget_bp)
        unreal.EditorAssetLibrary.save_loaded_asset(widget_bp)

    print("[MAIN MENU OK]")

if __name__ == "__main__":
    main()