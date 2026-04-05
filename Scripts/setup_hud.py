import unreal

# 1. Create the WBP_RacerHUD asset
unreal.EditorAssetLibrary.make_directory("/Game/KriiskoRacer/UI")

asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
factory = unreal.WidgetBlueprintFactory()

asset_name = "WBP_RacerHUD"
package_path = "/Game/KriiskoRacer/UI"
full_path = f"{package_path}/{asset_name}"

if unreal.EditorAssetLibrary.does_asset_exist(full_path):
    unreal.EditorAssetLibrary.delete_asset(full_path)

widget_bp = asset_tools.create_asset(asset_name, package_path, unreal.WidgetBlueprint, factory)

if widget_bp:
    # 2. Setup Widget Tree
    widget_tree = unreal.WidgetEditingLibrary.get_widget_tree(widget_bp)
    
    # Root: Canvas Panel
    root_canvas = widget_tree.construct_widget(unreal.CanvasPanel, "RootCanvas")
    unreal.WidgetEditingLibrary.set_root_widget(widget_bp, root_canvas)
    print(f"[OK] Added Root Canvas Panel.")

    # 3. Add Speed Text (Top-Right)
    speed_text = widget_tree.construct_widget(unreal.TextBlock, "SpeedText")
    unreal.WidgetEditingLibrary.add_child_to_widget(root_canvas, speed_text)
    
    slot = speed_text.slot
    if isinstance(slot, unreal.CanvasPanelSlot):
        # Anchor Top-Right
        slot.set_anchors(unreal.Anchors(minimum=[1.0, 0.0], maximum=[1.0, 0.0]))
        slot.set_alignment(unreal.Vector2D(1.0, 0.0))
        # (Position.x, Position.y, Size.x, Size.y)
        slot.set_offsets(unreal.Margin(-50.0, 50.0, 400.0, 100.0))
        print(f"[OK] Added SpeedText widget (Top-Right).")
    
    speed_text.set_text(unreal.Text("Speed: 0 km/h"))

    # 4. Add Lap Time Text (Top-Center)
    lap_text = widget_tree.construct_widget(unreal.TextBlock, "LapTimeText")
    unreal.WidgetEditingLibrary.add_child_to_widget(root_canvas, lap_text)
    
    slot = lap_text.slot
    if isinstance(slot, unreal.CanvasPanelSlot):
        # Anchor Top-Center
        slot.set_anchors(unreal.Anchors(minimum=[0.5, 0.0], maximum=[0.5, 0.0]))
        slot.set_alignment(unreal.Vector2D(0.5, 0.0))
        slot.set_offsets(unreal.Margin(0.0, 50.0, 400.0, 100.0))
        print(f"[OK] Added LapTimeText widget (Top-Center).")
    
    lap_text.set_text(unreal.Text("Lap: 0:00.0"))

    # 5. Add Best Lap Text (Top-Center Below Lap)
    best_text = widget_tree.construct_widget(unreal.TextBlock, "BestLapText")
    unreal.WidgetEditingLibrary.add_child_to_widget(root_canvas, best_text)
    
    slot = best_text.slot
    if isinstance(slot, unreal.CanvasPanelSlot):
        # Anchor Top-Center
        slot.set_anchors(unreal.Anchors(minimum=[0.5, 0.0], maximum=[0.5, 0.0]))
        slot.set_alignment(unreal.Vector2D(0.5, 0.0))
        slot.set_offsets(unreal.Margin(0.0, 100.0, 400.0, 100.0))
        print(f"[OK] Added BestLapText widget (Top-Center, offset down).")
    
    best_text.set_text(unreal.Text("Best: --"))

    # 6. Save and Compile
    unreal.EditorAssetLibrary.save_loaded_asset(widget_bp)
    # Compiling widgets in Python is done implicitly on save/create usually,
    # but there is no specific compile_widget function in standard API.
    # However, saving is usually enough for the editor to recognize it.
    print(f"[OK] Created and saved {asset_name}")
else:
    print(f"[ERROR] Failed to create {asset_name}")
