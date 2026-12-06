
import bpy
import os

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_monkey_add(size=2, location=(0,0,0))
obj = bpy.context.active_object
obj.name = "VisualTestSuzanne"

# Işık ekle
bpy.ops.object.light_add(type='SUN', location=(5, 5, 10))

bpy.ops.object.camera_add(location=(7, -7, 5), rotation=(1.047, 0, 0.785))
camera = bpy.context.active_object
bpy.context.scene.camera = camera

scene = bpy.context.scene
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = os.path.join(os.path.abspath("."), ".visual_qa_temp", "qa_render.png")
scene.render.resolution_x = 512
scene.render.resolution_y = 512
bpy.ops.render.render(write_still=True)
