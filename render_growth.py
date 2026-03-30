"""
Blender script — 成長アニメーションをEEVEEでレンダリング（透明背景PNG連番）
カメラを自動配置し、フレーム1〜120を480×480でレンダリング
"""
import bpy
import math
import os

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "renders", "frames")
os.makedirs(OUTPUT_DIR, exist_ok=True)

scene = bpy.context.scene
tree = bpy.data.objects.get("treegen_fine.011")

# === カメラ設定 ===
# 既存カメラがあれば削除
for obj in list(scene.objects):
    if obj.type == 'CAMERA' and obj.name.startswith('GrowCam'):
        bpy.data.objects.remove(obj, do_unlink=True)

cam_data = bpy.data.cameras.new("GrowCam")
cam_data.type = 'PERSP'
cam_data.lens = 50
cam = bpy.data.objects.new("GrowCam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam

# カメラの初期位置（やや上から見下ろし）
CAM_DISTANCE = 14.0
CAM_ELEVATION = math.radians(22)
CAM_START_ANGLE = math.radians(30)
CAM_END_ANGLE = math.radians(60)
CAM_LOOK_HEIGHT = 2.5

# カメラにTrack Toコンストレイントを追加
# 空のオブジェクトをターゲットに
target = bpy.data.objects.new("CamTarget", None)
target.location = (0, 0, CAM_LOOK_HEIGHT)
scene.collection.objects.link(target)

constraint = cam.constraints.new('TRACK_TO')
constraint.target = target
constraint.track_axis = 'TRACK_NEGATIVE_Z'
constraint.up_axis = 'UP_Y'

# === レンダリング設定 ===
scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 960
scene.render.resolution_y = 960
scene.render.resolution_percentage = 100
scene.render.film_transparent = True  # 透明背景
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'
scene.render.image_settings.compression = 50

# EEVEE設定
eevee = scene.eevee
eevee.taa_render_samples = 128

# ライティング確認（既存のライトを使用）
print("\n=== Lights in scene ===")
for obj in scene.objects:
    if obj.type == 'LIGHT':
        print(f"  {obj.name}: {obj.data.type}, energy={obj.data.energy}")

# 平面.001（地面）を非表示に（透明背景のため）
ground = bpy.data.objects.get("平面.001")
if ground:
    ground.hide_render = False
    print("Ground plane visible for render")

# === フレームごとにレンダリング ===
FRAME_START = 1
FRAME_END = 120
FALLBACK_FRAMES = {1: 0, 20: 1, 40: 2, 70: 3, 120: 4}

print(f"\n=== Rendering frames {FRAME_START}-{FRAME_END} ===")

for frame in range(FRAME_START, FRAME_END + 1):
    scene.frame_set(frame)

    # カメラ位置を更新（ゆっくり回転）
    t = (frame - FRAME_START) / (FRAME_END - FRAME_START)
    angle = CAM_START_ANGLE + t * (CAM_END_ANGLE - CAM_START_ANGLE)
    cam.location.x = CAM_DISTANCE * math.cos(CAM_ELEVATION) * math.sin(angle)
    cam.location.y = -CAM_DISTANCE * math.cos(CAM_ELEVATION) * math.cos(angle)
    cam.location.z = CAM_DISTANCE * math.sin(CAM_ELEVATION) + 1.0

    # 注視点も木の成長に合わせて少し上げる
    target.location.z = CAM_LOOK_HEIGHT * (0.3 + 0.7 * t)

    # レンダリング
    out_path = os.path.join(OUTPUT_DIR, f"frame_{frame:04d}.png")
    scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)

    size_kb = os.path.getsize(out_path) / 1024
    print(f"  Frame {frame}: {size_kb:.0f} KB")

    # Safari用フォールバック画像をコピー
    if frame in FALLBACK_FRAMES:
        stage = FALLBACK_FRAMES[frame]
        fallback_dir = os.path.join(os.path.dirname(OUTPUT_DIR))
        import shutil
        shutil.copy2(out_path, os.path.join(fallback_dir, f"fallback_stage{stage}.png"))
        print(f"  -> Saved as fallback_stage{stage}.png")

# クリーンアップ
bpy.data.objects.remove(cam, do_unlink=True)
bpy.data.objects.remove(target, do_unlink=True)

print("\n=== Render complete ===")
