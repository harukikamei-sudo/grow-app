"""
Blender file comprehensive inspector
Run: /Applications/Blender.app/Contents/MacOS/Blender -b "/Users/Friday/Desktop/tree 02のコピー.blend" -P inspect_full.py
"""
import bpy
import json
import sys

print("=" * 80)
print("BLENDER FILE FULL INSPECTION")
print("=" * 80)

# ============================================================
# 1. All objects list (type, visibility, parent-child)
# ============================================================
print("\n" + "=" * 80)
print("1. ALL OBJECTS (type, visibility, parent-child)")
print("=" * 80)

for obj in bpy.data.objects:
    parent_name = obj.parent.name if obj.parent else "(none)"
    children = [c.name for c in obj.children]
    hide_vp = obj.hide_viewport
    hide_render = obj.hide_render
    hide_get = obj.hide_get
    visible_get = None
    # Check collection visibility
    collections = [c.name for c in obj.users_collection]

    print(f"\n  Object: '{obj.name}'")
    print(f"    Type: {obj.type}")
    print(f"    Parent: {parent_name}")
    print(f"    Children: {children if children else '(none)'}")
    print(f"    hide_viewport: {hide_vp}, hide_render: {hide_render}, hide_get: {hide_get}")
    print(f"    Collections: {collections}")
    print(f"    Location: {list(obj.location)}")
    print(f"    Scale: {list(obj.scale)}")
    print(f"    Rotation (euler): {list(obj.rotation_euler)}")

    # List modifiers
    if obj.modifiers:
        print(f"    Modifiers:")
        for mod in obj.modifiers:
            print(f"      - '{mod.name}' (type={mod.type})")
            if mod.type == 'NODES' and mod.node_group:
                print(f"        Node Group: '{mod.node_group.name}'")

    # List material slots
    if obj.material_slots:
        print(f"    Material Slots:")
        for i, slot in enumerate(obj.material_slots):
            mat_name = slot.material.name if slot.material else "(empty)"
            print(f"      [{i}] '{mat_name}' (link={slot.link})")

# ============================================================
# 2. Geometry Nodes inspection for treegen_fine.011
# ============================================================
print("\n" + "=" * 80)
print("2. GEOMETRY NODES INSPECTION")
print("=" * 80)

def inspect_node_tree(node_tree, depth=0):
    """Recursively inspect a node tree."""
    indent = "  " * (depth + 1)
    print(f"{indent}Node Tree: '{node_tree.name}' (type={node_tree.type})")
    print(f"{indent}  Inputs (interface):")
    if hasattr(node_tree, 'interface'):
        iface = node_tree.interface
        for item in iface.items_tree:
            print(f"{indent}    - '{item.name}' (type={item.item_type}, socket_type={item.socket_type if hasattr(item, 'socket_type') else 'N/A'})")
            if hasattr(item, 'default_value'):
                print(f"{indent}      default_value: {item.default_value}")

    print(f"{indent}  Nodes ({len(node_tree.nodes)}):")
    for node in node_tree.nodes:
        print(f"{indent}    Node: '{node.name}' (type={node.type}, bl_idname={node.bl_idname})")
        print(f"{indent}      label: '{node.label}'")
        print(f"{indent}      mute: {node.mute}")

        # Print inputs
        for inp in node.inputs:
            val = None
            try:
                val = inp.default_value
                # Convert Color/Vector to list for readability
                if hasattr(val, '__iter__') and not isinstance(val, str):
                    val = list(val)
            except:
                val = "(no default)"
            linked = [f"'{l.from_node.name}'.'{l.from_socket.name}'" for l in inp.links] if inp.links else []
            print(f"{indent}      input '{inp.name}' ({inp.type}): default={val}, links={linked}")

        # Print outputs
        for out in node.outputs:
            linked_to = [f"'{l.to_node.name}'.'{l.to_socket.name}'" for l in out.links] if out.links else []
            if linked_to:
                print(f"{indent}      output '{out.name}' ({out.type}): -> {linked_to}")

        # Special handling for Set Material node
        if node.type == 'SET_MATERIAL' or node.bl_idname == 'GeometryNodeSetMaterial':
            mat = None
            # The material is typically in inputs[2] or a specific input
            for inp in node.inputs:
                if inp.type == 'MATERIAL':
                    if inp.default_value:
                        mat = inp.default_value.name
                    print(f"{indent}      ** SET MATERIAL: material='{mat}' **")

        # If this is a Group node, recurse into the sub-tree
        if node.type == 'GROUP' and node.node_tree:
            print(f"{indent}      >> Entering sub-group '{node.node_tree.name}' >>")
            inspect_node_tree(node.node_tree, depth + 2)
            print(f"{indent}      << Leaving sub-group '{node.node_tree.name}' <<")

    print(f"{indent}  Links ({len(node_tree.links)}):")
    for link in node_tree.links:
        print(f"{indent}    '{link.from_node.name}'.'{link.from_socket.name}' -> '{link.to_node.name}'.'{link.to_socket.name}'")


# Find treegen_fine.011 object
target_obj = bpy.data.objects.get("treegen_fine.011")
if target_obj:
    print(f"\n  Found object 'treegen_fine.011'")
    for mod in target_obj.modifiers:
        if mod.type == 'NODES' and mod.node_group:
            print(f"\n  Modifier '{mod.name}' -> Node Group '{mod.node_group.name}'")

            # Print modifier input values (the parameters exposed on the modifier)
            print(f"\n  Modifier Input Values:")
            for key in mod.keys():
                val = mod[key]
                try:
                    if hasattr(val, 'name'):
                        print(f"    '{key}': {val.name} (type={type(val).__name__})")
                    elif hasattr(val, '__iter__') and not isinstance(val, str):
                        print(f"    '{key}': {list(val)} (type={type(val).__name__})")
                    else:
                        print(f"    '{key}': {val} (type={type(val).__name__})")
                except:
                    print(f"    '{key}': {val}")

            inspect_node_tree(mod.node_group)
else:
    print("  WARNING: 'treegen_fine.011' not found!")
    print("  Available objects:", [o.name for o in bpy.data.objects])

# Also inspect ALL node groups in the file
print("\n" + "-" * 60)
print("ALL NODE GROUPS IN FILE:")
print("-" * 60)
for ng in bpy.data.node_groups:
    print(f"\n  Node Group: '{ng.name}' (type={ng.type})")
    if ng.type == 'GEOMETRY':
        inspect_node_tree(ng)

# ============================================================
# 3. All materials - complete node trees
# ============================================================
print("\n" + "=" * 80)
print("3. ALL MATERIALS - COMPLETE NODE TREES")
print("=" * 80)

for mat in bpy.data.materials:
    print(f"\n  Material: '{mat.name}'")
    print(f"    use_nodes: {mat.use_nodes}")
    print(f"    blend_method: {getattr(mat, 'blend_method', 'N/A')}")

    if mat.use_nodes and mat.node_tree:
        nt = mat.node_tree
        print(f"    Node Tree: '{nt.name}' ({len(nt.nodes)} nodes, {len(nt.links)} links)")

        for node in nt.nodes:
            print(f"\n      Node: '{node.name}' (type={node.type}, bl_idname={node.bl_idname})")
            print(f"        label: '{node.label}', location: {list(node.location)}")

            # Print all inputs with values
            for inp in node.inputs:
                val = None
                try:
                    val = inp.default_value
                    if hasattr(val, '__iter__') and not isinstance(val, str):
                        val = list(val)
                except:
                    val = "(no default)"
                linked = [f"'{l.from_node.name}'.'{l.from_socket.name}'" for l in inp.links] if inp.links else []
                if val != "(no default)" or linked:
                    print(f"        input '{inp.name}': default={val}, links={linked}")

            # Print all outputs with links
            for out in node.outputs:
                linked_to = [f"'{l.to_node.name}'.'{l.to_socket.name}'" for l in out.links] if out.links else []
                if linked_to:
                    print(f"        output '{out.name}': -> {linked_to}")

        print(f"\n      Links:")
        for link in nt.links:
            print(f"        '{link.from_node.name}'.'{link.from_socket.name}' -> '{link.to_node.name}'.'{link.to_socket.name}'")
    else:
        print(f"    (no node tree)")
        print(f"    diffuse_color: {list(mat.diffuse_color)}")

# ============================================================
# 4. Image textures
# ============================================================
print("\n" + "=" * 80)
print("4. IMAGE TEXTURES")
print("=" * 80)

if bpy.data.images:
    for img in bpy.data.images:
        print(f"\n  Image: '{img.name}'")
        print(f"    filepath: '{img.filepath}'")
        print(f"    filepath_raw: '{img.filepath_raw}'")
        print(f"    packed_file: {img.packed_file is not None}")
        print(f"    source: {img.source}")
        print(f"    size: {img.size[0]}x{img.size[1]}")
        print(f"    channels: {img.channels}")
        print(f"    file_format: {img.file_format}")
else:
    print("  (no images in file)")

# ============================================================
# 5. Material index distribution per frame
# ============================================================
print("\n" + "=" * 80)
print("5. MATERIAL INDEX DISTRIBUTION PER FRAME")
print("=" * 80)

frames_to_check = [1, 20, 40, 70, 120]

if target_obj:
    depsgraph = bpy.context.evaluated_depsgraph_get()

    for frame in frames_to_check:
        bpy.context.scene.frame_set(frame)
        depsgraph = bpy.context.evaluated_depsgraph_get()

        eval_obj = target_obj.evaluated_get(depsgraph)

        # Try to get mesh from evaluated object
        try:
            mesh = eval_obj.to_mesh()
            if mesh:
                mat_index_count = {}
                total_faces = len(mesh.polygons)

                for poly in mesh.polygons:
                    idx = poly.material_index
                    mat_index_count[idx] = mat_index_count.get(idx, 0) + 1

                print(f"\n  Frame {frame}:")
                print(f"    Total polygons: {total_faces}")
                print(f"    Total vertices: {len(mesh.vertices)}")
                print(f"    Total edges: {len(mesh.edges)}")
                print(f"    Material slots on evaluated obj: {len(eval_obj.material_slots)}")
                for i, slot in enumerate(eval_obj.material_slots):
                    mat_name = slot.material.name if slot.material else "(empty)"
                    count = mat_index_count.get(i, 0)
                    pct = (count / total_faces * 100) if total_faces > 0 else 0
                    print(f"      slot[{i}] '{mat_name}': {count} faces ({pct:.1f}%)")

                # Check for any material indices not matching slots
                for idx in sorted(mat_index_count.keys()):
                    if idx >= len(eval_obj.material_slots):
                        print(f"      ** ORPHAN index [{idx}]: {mat_index_count[idx]} faces (no slot!)")

                eval_obj.to_mesh_clear()
            else:
                print(f"\n  Frame {frame}: (no mesh generated)")
        except Exception as e:
            print(f"\n  Frame {frame}: ERROR - {e}")
else:
    print("  Cannot evaluate - target object not found")

# ============================================================
# 6. Analysis: How Geometry Nodes use マテリアル vs 紅葉マテリアル
# ============================================================
print("\n" + "=" * 80)
print("6. HOW GEOMETRY NODES DISTINGUISH マテリアル vs 紅葉マテリアル")
print("=" * 80)

def find_material_usage_in_tree(node_tree, path=""):
    """Find all material-related nodes in a geometry node tree."""
    results = []
    current_path = f"{path}/{node_tree.name}" if path else node_tree.name

    for node in node_tree.nodes:
        # Check for Set Material nodes
        if node.bl_idname == 'GeometryNodeSetMaterial':
            mat_input = None
            selection_input = None
            geo_input = None

            for inp in node.inputs:
                if inp.type == 'MATERIAL':
                    if inp.default_value:
                        mat_input = inp.default_value.name
                    links = [f"'{l.from_node.name}'.'{l.from_socket.name}'" for l in inp.links]
                    if links:
                        mat_input = f"LINKED from {links}"
                if inp.name == 'Selection':
                    sel_links = [f"'{l.from_node.name}'.'{l.from_socket.name}'" for l in inp.links]
                    if sel_links:
                        selection_input = f"LINKED from {sel_links}"
                    else:
                        try:
                            selection_input = f"default={inp.default_value}"
                        except:
                            selection_input = "N/A"
                if inp.name == 'Geometry':
                    geo_links = [f"'{l.from_node.name}'.'{l.from_socket.name}'" for l in inp.links]
                    if geo_links:
                        geo_input = f"from {geo_links}"

            results.append({
                'path': current_path,
                'node': node.name,
                'material': mat_input,
                'selection': selection_input,
                'geometry_from': geo_input,
                'mute': node.mute
            })

        # Check for Material input nodes
        if node.bl_idname == 'GeometryNodeInputMaterial':
            mat_name = node.material.name if node.material else "(none)"
            outputs = []
            for out in node.outputs:
                for l in out.links:
                    outputs.append(f"'{l.to_node.name}'.'{l.to_socket.name}'")
            results.append({
                'path': current_path,
                'node': node.name,
                'type': 'Material Input',
                'material': mat_name,
                'outputs_to': outputs
            })

        # Recurse into sub-groups
        if node.type == 'GROUP' and node.node_tree:
            results.extend(find_material_usage_in_tree(node.node_tree, current_path))

    return results

# Search in all geometry node groups
for ng in bpy.data.node_groups:
    if ng.type == 'GEOMETRY':
        print(f"\n  Searching in node group '{ng.name}':")
        results = find_material_usage_in_tree(ng)
        if results:
            for r in results:
                print(f"\n    {r}")
        else:
            print("    (no material-related nodes found)")

# Also check modifier inputs specifically
if target_obj:
    print(f"\n  Checking modifier inputs on 'treegen_fine.011':")
    for mod in target_obj.modifiers:
        if mod.type == 'NODES' and mod.node_group:
            ng = mod.node_group
            # Check interface items for material inputs
            if hasattr(ng, 'interface'):
                for item in ng.interface.items_tree:
                    if hasattr(item, 'socket_type') and 'MATERIAL' in str(item.socket_type):
                        # Find the corresponding modifier value
                        # The identifier maps to mod[identifier]
                        identifier = item.identifier
                        try:
                            val = mod[identifier]
                            val_name = val.name if hasattr(val, 'name') else str(val)
                        except:
                            val_name = "(not set)"
                        print(f"    Interface item '{item.name}' (id={identifier}): value='{val_name}'")

print("\n" + "=" * 80)
print("INSPECTION COMPLETE")
print("=" * 80)
