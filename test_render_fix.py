
import bpy
import os
import mathutils

# 1. Sahneyi temizle
bpy.ops.wm.read_factory_settings(use_empty=True)

# 2. Işıklandırma ekle (Siyah render'ı önlemek için kritik)
light_data = bpy.data.lights.new(name="Sun", type='SUN')
light_data.energy = 5.0
light_obj = bpy.data.objects.new(name="Sun", object_data=light_data)
bpy.context.collection.objects.link(light_obj)
light_obj.location = (5, 5, 10)

# 3. Basit bir model ekle
bpy.ops.mesh.primitive_cube_add(size=2, location=(0,0,0))
car = bpy.context.active_object
car.name = "Test_Object"

# 4. Kamera ekle
bpy.ops.object.camera_add(location=(5, -5, 5))
camera = bpy.context.active_object
camera.rotation_euler = (1.1, 0, 0.78)
bpy.context.scene.camera = camera

# 5. Render ayarları
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE_NEXT'
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = "test_render_fix.png"
scene.render.resolution_x = 512
scene.render.resolution_y = 512

# 6. Render al
bpy.ops.render.render(write_still=True)
print("RENDER_SUCCESS")
