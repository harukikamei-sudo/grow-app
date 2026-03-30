"""Blender scene inspector — オブジェクト・モディファイア・マテリアル一覧"""
import bpy

scene = bpy.context.scene
print(f"\n=== Scene: {scene.name} ===")
print(f"Frame range: {scene.frame_start} - {scene.frame_end}")
print(f"Current frame: {scene.frame_current}")

for obj in scene.objects:
    print(f"\nObject: '{obj.name}'  Type: {obj.type}  Visible: {not obj.hide_viewport}")
    print(f"  Location: {tuple(round(v, 3) for v in obj.location)}")
    if hasattr(obj, 'modifiers') and len(obj.modifiers) > 0:
        for m in obj.modifiers:
            print(f"  Modifier: {m.name} ({m.type})")
            if m.type == 'NODES' and m.node_group:
                print(f"    Node group: {m.node_group.name}")
    if hasattr(obj, 'data') and obj.data and hasattr(obj.data, 'materials'):
        mats = [m.name if m else 'None' for m in obj.data.materials]
        print(f"  Materials: {mats}")
    if obj.type == 'MESH' and obj.data:
        print(f"  Vertices: {len(obj.data.vertices)}")

# Check frames with depsgraph
print("\n=== Frame test (evaluated mesh vertex counts) ===")
for frame in [1, 20, 40, 70, 120]:
    scene.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    for obj in scene.objects:
        if obj.type == 'MESH' or any(m.type == 'NODES' for m in obj.modifiers):
            ev = obj.evaluated_get(dg)
            mesh = ev.to_mesh()
            if mesh:
                print(f"  Frame {frame}: '{obj.name}' -> {len(mesh.vertices)} verts, {len(mesh.polygons)} polys")
                ev.to_mesh_clear()
