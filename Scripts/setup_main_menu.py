import unreal

def create_button_with_label(widget_tree, parent, name, label_text, position, size, anchors=[0.5, 0.5], alignment=[0.5, 0.5]):
    """Helper to create a button with a nested text label and specific layout."""
    btn = widget_tree.construct_widget(unreal.Button, name)
    unreal.WidgetEditingLibrary.add_child_to_widget(parent, btn)
    
    slot = btn.slot
    if isinstance(slot, unreal.CanvasPanelSlot):
        slot.set_anchors(unreal.Anchors(minimum=anchors, maximum=anchors))
        slot.set_alignment(unreal.Vector2D(alignment[0], alignment[1]))
        slot.set_offsets(unreal.Margin(position[0], position[1], size[0], size[1]))
    
    label = widget_tree.construct_widget(unreal.TextBlock, f"Label_{name}")
    unreal.WidgetEditingLibrary.add_child_to_widget(btn, label)
    label.set_text(unreal.Text(label_text))
    
    return btn

def create_widget_base(asset_name, title_text):
    """Standard base for the menu widgets: Asset creation, Root Canvas, and Title."""
    asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
    factory = unreal.WidgetBlueprintFactory()
    package_path = "/Game/KriiskoRacer/UI"
    full_path = f"{package_path}/{asset_name}"
    
    if unreal.EditorAssetLibrary.does_asset_exist(full_path):
        unreal.EditorAssetLibrary.delete_asset(full_path)
    
    wbp = asset_tools.create_asset(asset_name, package_path, unreal.WidgetBlueprint, factory)
    tree = unreal.WidgetEditingLibrary.get_widget_tree(wbp)
    
    root = tree.construct_widget(unreal.CanvasPanel, "RootCanvas")
    unreal.WidgetEditingLibrary.set_root_widget(wbp, root)
    
    # Title
    title = tree.construct_widget(unreal.TextBlock, "TitleText")
    unreal.WidgetEditingLibrary.add_child_to_widget(root, title)
    slot = title.slot
    if isinstance(slot, unreal.CanvasPanelSlot):
        slot.set_anchors(unreal.Anchors(minimum=[0.5, 0.2], maximum=[0.5, 0.2]))
        slot.set_alignment(unreal.Vector2D(0.5, 0.5))
        slot.set_offsets(unreal.Margin(0.0, 0.0, 800.0, 100.0))
    title.set_text(unreal.Text(title_text))
    # Note: Font size can't be easily set in Python without FontData structures
    
    return wbp, tree, root

# --- 1. WBP_MainMenu ---
wbp, tree, root = create_widget_base("WBP_MainMenu", "KRIISKO RACER")
create_button_with_label(tree, root, "BtnPlay", "PLAY", [0, 0], [300, 80])
create_button_with_label(tree, root, "BtnSettings", "SETTINGS", [0, 100], [300, 80])
create_button_with_label(tree, root, "BtnQuit", "QUIT", [0, 200], [300, 80])
unreal.EditorAssetLibrary.save_loaded_asset(wbp)
print(f"[OK] Created WBP_MainMenu")

# --- 2. WBP_Settings ---
wbp, tree, root = create_widget_base("WBP_Settings", "SETTINGS")
# ComboBox
dropdown = tree.construct_widget(unreal.ComboBoxString, "ResolutionDropdown")
unreal.WidgetEditingLibrary.add_child_to_widget(root, dropdown)
slot = dropdown.slot
if isinstance(slot, unreal.CanvasPanelSlot):
    slot.set_anchors(unreal.Anchors(minimum=[0.5, 0.4], maximum=[0.5, 0.4]))
    slot.set_alignment(unreal.Vector2D(0.5, 0.5))
    slot.set_offsets(unreal.Margin(0.0, 0.0, 400.0, 60.0))
dropdown.add_option("1920x1080")
dropdown.add_option("1280x720")
dropdown.add_option("2560x1440")
dropdown.set_selected_option("1920x1080")

# Slider
slider = tree.construct_widget(unreal.Slider, "VolumeSlider")
unreal.WidgetEditingLibrary.add_child_to_widget(root, slider)
slot = slider.slot
if isinstance(slot, unreal.CanvasPanelSlot):
    slot.set_anchors(unreal.Anchors(minimum=[0.5, 0.6], maximum=[0.5, 0.6]))
    slot.set_alignment(unreal.Vector2D(0.5, 0.5))
    slot.set_offsets(unreal.Margin(0.0, 0.0, 400.0, 40.0))
slider.set_value(0.8)

create_button_with_label(tree, root, "BtnBack", "BACK", [0, 300], [200, 60])
unreal.EditorAssetLibrary.save_loaded_asset(wbp)
print(f"[OK] Created WBP_Settings")

# --- 3. WBP_CarSelect ---
wbp, tree, root = create_widget_base("WBP_CarSelect", "SELECT YOUR CAR")
create_button_with_label(tree, root, "BtnOffroadCar", "OFFROAD CAR", [-200, 0], [300, 100])
create_button_with_label(tree, root, "BtnSportsCar", "SPORTS CAR", [200, 0], [300, 100])
create_button_with_label(tree, root, "BtnConfirm", "CONFIRM", [0, 200], [200, 80])
unreal.EditorAssetLibrary.save_loaded_asset(wbp)
print(f"[OK] Created WBP_CarSelect")

# --- 4. WBP_PauseMenu ---
wbp, tree, root = create_widget_base("WBP_PauseMenu", "PAUSED")
create_button_with_label(tree, root, "BtnResume", "RESUME", [0, 0], [300, 80])
create_button_with_label(tree, root, "BtnQuitToMenu", "QUIT TO MENU", [0, 100], [300, 80])
unreal.EditorAssetLibrary.save_loaded_asset(wbp)
print(f"[OK] Created WBP_PauseMenu")
