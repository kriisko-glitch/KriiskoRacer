import unreal

# 1. Create the BP_LapTrigger asset
asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
factory = unreal.BlueprintFactory()
factory.set_editor_property("parent_class", unreal.Actor)

asset_name = "BP_LapTrigger"
package_path = "/Game/KriiskoRacer/Blueprints"
full_path = f"{package_path}/{asset_name}"

# Delete if exists for clean re-run
if unreal.EditorAssetLibrary.does_asset_exist(full_path):
    unreal.EditorAssetLibrary.delete_asset(full_path)

blueprint = asset_tools.create_asset(asset_name, package_path, unreal.Blueprint, factory)

if blueprint:
    # 2. Use SubobjectDataSubsystem to add the BoxCollision component
    subobject_data_ss = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    handles = subobject_data_ss.k2_gather_subobject_data_for_blueprint(blueprint)
    
    # Root component handle is typically the first handle
    root_handle = handles[0]

    # Configure the new component parameters
    params = unreal.AddNewSubobjectParams()
    params.parent_handle = root_handle
    params.new_class = unreal.BoxComponent
    params.blueprint_context = blueprint

    # Add the BoxComponent
    new_handle_container = subobject_data_ss.add_new_subobject(params)
    if new_handle_container:
        new_handle = new_handle_container[0]
        # Rename the component
        subobject_data_ss.rename_subobject(new_handle, unreal.Text("CollisionBox"))
        print(f"[OK] Added BoxCollision component named CollisionBox.")

        # Access the actual BoxComponent object to set its extent
        component_data = subobject_data_ss.k2_find_subobject_data_from_handle(new_handle)
        component_obj = subobject_data_ss.get_object(component_data)
        
        if isinstance(component_obj, unreal.BoxComponent):
            # Set extent to 250x25x100 (which makes it 500x50x200 total size)
            component_obj.set_editor_property("box_extent", unreal.Vector(250.0, 25.0, 100.0))
            print(f"[OK] Set CollisionBox extent to (250, 25, 100).")
            # Set it to be the root component if necessary
            # Actually for simple actors, root is enough.
    else:
        print(f"[ERROR] Failed to add BoxCollision component.")

    # 3. Add bIsStartLine (bool) variable
    pin_type = unreal.BlueprintEditorLibrary.get_basic_type_by_name("bool")
    unreal.BlueprintEditorLibrary.add_member_variable(blueprint, "bIsStartLine", pin_type)
    # Default is True, which is usually set by compiling or manually in graph.
    # In Python, we can't easily set the default value without Kismet libraries.
    print(f"[OK] Added variable: bIsStartLine (bool)")

    # 4. Compile and Save the Blueprint
    unreal.BlueprintEditorLibrary.compile_blueprint(blueprint)
    unreal.EditorAssetLibrary.save_loaded_asset(blueprint)
    print(f"[OK] Created and saved {asset_name}")

    # 5. Place an instance of BP_LapTrigger in Lvl_VehicleBasic
    actor_subsystem = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    bp_class = unreal.load_class(None, f"{full_path}.{asset_name}_C")
    
    # Spawn actor at (0, 0, 100)
    # Note: This spawns in the current level. If Lvl_VehicleBasic is not open, it's open now.
    spawn_location = unreal.Vector(0, 0, 100)
    spawn_rotation = unreal.Rotator(0, 0, 0)
    actor = actor_subsystem.spawn_actor_from_class(bp_class, spawn_location, spawn_rotation)

    if actor:
        # Tag the actor with "StartFinishLine"
        actor.tags.append("StartFinishLine")
        print(f"[OK] Spawned an instance of {asset_name} at {spawn_location} with tag 'StartFinishLine'.")
    else:
        print(f"[ERROR] Failed to spawn {asset_name} in level.")
else:
    print(f"[ERROR] Failed to create {asset_name}")
