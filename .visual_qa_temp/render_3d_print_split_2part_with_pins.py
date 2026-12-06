
import bpy
import os
import mathutils

bpy.ops.wm.read_factory_settings(use_empty=True)

bpy.ops.mesh.primitive_cube_add(size=2, location=(0,0,0))
car = bpy.context.active_object
car.name = "CarBody_3D_Print_Split_2Part_With_Pins"
car.scale = (2.1, 1.1, 1.1)

is_split = True
if is_split:
    bpy.ops.mesh.primitive_cylinder_add(radius=0.15, depth=0.8, location=(0, 0, 0))
    pin = bpy.context.active_object
    pin.name = "Alignment_Pin"

has_acc = True
if has_acc:
    bpy.ops.mesh.primitive_cube_add(size=0.6, location=(0.8, 0, 0.7))
    acc = bpy.context.active_object
    acc.name = "Accessory_Part"

mat = bpy.data.materials.new(name="Mat_3D_Print_Split_2Part_With_Pins")
mat.use_nodes = True
bsdf = mat.node_tree.nodes.get("Principled BSDF")
if bsdf:
    bsdf.inputs['Base Color'].default_value = (0.9, 0.9, 0.9, 1)
car.data.materials.append(mat)

# Bounding box tabanlı otomatik kadraj ve kamera konumlandırma (kadrajın %65-%80'ini dolduracak şekilde)
bpy.ops.object.camera_add(location=(0, 0, 0))
camera = bpy.context.active_object
bpy.context.scene.camera = camera

bpy.context.view_layer.update()
bbox = [car.matrix_world @ mathutils.Vector(v) for v in car.bound_box]
min_v = mathutils.Vector((min(v.x for v in bbox), min(v.y for v in bbox), min(v.z for v in bbox)))
max_v = mathutils.Vector((max(v.x for v in bbox), max(v.y for v in bbox), max(v.z for v in bbox)))
center = (min_v + max_v) * 0.5
dims = max_v - min_v
max_dim = max(dims.x, dims.y, dims.z)

distance = max_dim * 2.2
camera.location = (
    center.x + distance * 0.6,
    center.y - distance * 0.6,
    center.z + distance * 0.5
)
direction = center - camera.location
rot_quat = direction.to_track_view('-Z', 'Y')
camera.rotation_euler = rot_quat.to_euler()

bpy.ops.object.light_add(type='SUN', location=(10, 10, 15))

scene = bpy.context.scene
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = r"C:\Users\Paprika\AppData\Roaming\Blender Foundation\Blender\5.1\scripts\addons\rc_body_generator\.visual_qa_temp\qa_render_3d_print_split_2part_with_pins.png"
scene.render.resolution_x = 512
scene.render.resolution_y = 512
bpy.ops.render.render(write_still=True)
print("STYLE_RENDER_DONE")
