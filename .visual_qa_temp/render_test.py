
import bpy
import os

bpy.ops.wm.read_factory_settings(use_empty=True)
# Test küpü / araba gövde silüeti oluştur
bpy.ops.mesh.primitive_cube_add(size=2, location=(0,0,0))
cube = bpy.context.active_object
cube.name = "CarBody_VisualTest"

# Kamera ekle
bpy.ops.object.camera_add(location=(7, -7, 5), rotation=(1.047, 0, 0.785))
camera = bpy.context.active_object
bpy.context.scene.camera = camera

# Render ayarları
scene = bpy.context.scene
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = os.path.join(os.path.abspath("."), ".visual_qa_temp", "qa_render.png")
scene.render.resolution_x = 512
scene.render.resolution_y = 512
bpy.ops.render.render(write_still=True)
print("VISUAL_QA_RENDER_DONE")
