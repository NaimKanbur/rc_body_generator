import bpy
import os
import sys

# Blender'ın kurulu olduğu dizini veya python yolunu eklemek gerekebilir
# Ancak bu ortamda Blender'ın kendi python'ı ile çalıştırılmalı.
# Şimdilik sadece render mantığını düzeltelim.

def setup_render_scene(filename):
    # Sahneyi temizle
    bpy.ops.wm.read_factory_settings(use_empty=True)
    
    # Işıklandırma (Daha güçlü ve doğru konumda)
    bpy.ops.object.light_add(type='SUN', location=(5, 5, 10))
    light = bpy.context.active_object
    light.data.energy = 10.0
    
    # Kamera (Daha geniş açı)
    bpy.ops.object.camera_add(location=(8, -8, 6))
    camera = bpy.context.active_object
    camera.rotation_euler = (1.1, 0, 0.785)
    bpy.context.scene.camera = camera
    
    # Render ayarları
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.image_settings.file_format = 'PNG'
    scene.render.filepath = filename
    scene.render.resolution_x = 1024
    scene.render.resolution_y = 1024
    
    # Dünya (Arka planı aydınlat)
    world = bpy.data.worlds.new("TestWorld")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.9, 0.9, 0.9, 1)
    
    return scene

def render_test_case(filename, body_func):
    scene = setup_render_scene(filename)
    body_func()
    
    # Materyal ata
    for obj in bpy.context.scene.objects:
        if obj.type == 'MESH':
            mat = bpy.data.materials.new(name="BodyMat")
            mat.use_nodes = True
            # Principled BSDF'in doğru düğümünü bul
            bsdf = mat.node_tree.nodes.get("Principled BSDF")
            if bsdf:
                bsdf.inputs[0].default_value = (0.8, 0.2, 0.2, 1)
            obj.data.materials.append(mat)
            
    # Render
    bpy.ops.render.render(write_still=True)
    print(f"RENDER_SUCCESS: {filename}")

def create_simple_body():
    bpy.ops.mesh.primitive_cube_add(size=2)
    obj = bpy.context.active_object
    obj.scale = (1, 2, 0.5)
    
render_test_case("qa_render_fixed.png", create_simple_body)
