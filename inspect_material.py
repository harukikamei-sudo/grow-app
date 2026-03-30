"""マテリアルのノードツリーを詳細に調査"""
import bpy

for mat_name in ['マテリアル', '紅葉マテリアル', 'Material.001', 'マテリアル.001']:
    mat = bpy.data.materials.get(mat_name)
    if not mat or not mat.use_nodes:
        continue
    print(f"\n=== {mat_name} ===")
    for node in mat.node_tree.nodes:
        print(f"  Node: {node.name} ({node.type})")
        for inp in node.inputs:
            if inp.is_linked:
                for link in inp.links:
                    print(f"    Input '{inp.name}' <- {link.from_node.name}.{link.from_socket.name}")
            elif hasattr(inp, 'default_value'):
                try:
                    val = tuple(round(v, 3) for v in inp.default_value) if hasattr(inp.default_value, '__iter__') else round(inp.default_value, 3)
                except:
                    val = inp.default_value
                print(f"    Input '{inp.name}' = {val}")
