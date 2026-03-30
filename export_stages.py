"""
Blender script — マテリアル修正 + GLBエクスポート
マテリアルのBase Colorをノード接続から固定色に変更してglTF互換にする
"""
import bpy
import os

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models")
os.makedirs(OUTPUT_DIR, exist_ok=True)

STAGES = [
    (1,   "stage0_seed"),
    (20,  "stage1_sprout"),
    (40,  "stage2_trunk"),
    (70,  "stage3_branches"),
    (120, "stage4_full"),
]

scene = bpy.context.scene
source = bpy.data.objects.get("treegen_fine.011")

# === マテリアル修正 ===
# 「マテリアル」: Base Color が ミックスノード経由で画像テクスチャに繋がっている
# → Geometry Nodes評価メッシュにUVがないため白になる
# → ミックスノードのColor2 (0.8, 0.08, 0.02) = 樹皮色 を直接設定
mat_bark = bpy.data.materials.get("マテリアル")
if mat_bark and mat_bark.use_nodes:
    bsdf = None
    mix_node = None
    for node in mat_bark.node_tree.nodes:
        if node.type == 'BSDF_PRINCIPLED':
            bsdf = node
        if node.type == 'MIX_RGB' and node.name == 'ミックス (旧)':
            mix_node = node

    if bsdf and mix_node:
        # ミックスノードからBSDFへのリンクを切断
        for link in mat_bark.node_tree.links:
            if link.to_node == bsdf and link.to_socket.name == 'Base Color':
                mat_bark.node_tree.links.remove(link)
                break
        # 樹皮色を直接設定
        bsdf.inputs['Base Color'].default_value = (0.45, 0.22, 0.08, 1.0)
        bsdf.inputs['Roughness'].default_value = 0.9
        print("Fixed 'マテリアル' Base Color -> brown bark (0.45, 0.22, 0.08)")

print(f"Source: {source.name}")

for frame, name in STAGES:
    print(f"\n=== {name} (frame {frame}) ===")
    scene.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()

    eval_obj = source.evaluated_get(dg)
    mesh = bpy.data.meshes.new_from_object(eval_obj)

    tmp = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(tmp)

    for mat in eval_obj.data.materials:
        tmp.data.materials.append(mat)

    print(f"  {len(mesh.vertices)} verts, {len(mesh.polygons)} polys")
    print(f"  Materials: {[m.name for m in tmp.data.materials if m]}")

    bpy.ops.object.select_all(action='DESELECT')
    tmp.select_set(True)
    bpy.context.view_layer.objects.active = tmp

    out_path = os.path.join(OUTPUT_DIR, f"{name}.glb")
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format='GLB',
        use_selection=True,
        export_apply=True,
        export_draco_mesh_compression_enable=True,
        export_draco_mesh_compression_level=6,
        export_materials='EXPORT',
    )
    size_kb = os.path.getsize(out_path) / 1024
    print(f"  Exported: {size_kb:.1f} KB")

    bpy.data.objects.remove(tmp, do_unlink=True)
    bpy.data.meshes.remove(mesh)

print("\n=== Done ===")
