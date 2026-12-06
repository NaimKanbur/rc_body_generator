
import bpy
import os
import mathutils

# Render dizinini dinamik al
base_dir = os.path.dirname(os.path.abspath(__file__))

def setup_render_scene(filename):
    # Mevcut sahneyi temizle
    bpy.ops.wm.read_factory_settings(use_empty=True)
    
    # Işıklandırma ekle
    bpy.ops.object.light_add(type='SUN', location=(5, 5, 10))
    light = bpy.context.active_object
    light.data.energy = 10.0
    
    # Kamera ekle
    bpy.ops.object.camera_add(location=(10, -10, 8))
    camera = bpy.context.active_object
    camera.rotation_euler = (1.1, 0, 0.785)
    bpy.context.scene.camera = camera
    
    # Render ayarları
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.image_settings.file_format = 'PNG'
    scene.render.filepath = os.path.join(base_dir, filename)
    scene.render.resolution_x = 1024
    scene.render.resolution_y = 1024
    
    # Dünya arka planı (Açık gri, siyah değil)
    world = bpy.data.worlds.new("TestWorld")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.8, 0.8, 0.8, 1)
    
    return scene

def render_test_case(filename, body_func):
    scene = setup_render_scene(filename)
    body_func()
    
    # Nesneyi merkeze al ve materyal ata
    for obj in bpy.context.scene.objects:
        if obj.type == 'MESH':
            mat = bpy.data.materials.new(name="BodyMat")
            mat.use_nodes = True
            mat.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (0.1, 0.5, 0.8, 1)
            obj.data.materials.append(mat)
            
    bpy.ops.render.render(write_still=True)
    print(f"RENDER_SUCCESS: {filename}")

def create_simple_body():
    # Basit bir araba gövdesi simülasyonu
    bpy.ops.mesh.primitive_cube_add(size=2)
    obj = bpy.context.active_object
    obj.scale = (1, 2, 0.5)
    
    # Aksesuar simülasyonu (yüzeye yapışık)
    bpy.ops.mesh.primitive_cube_add(size=0.2, location=(0, 2, 0.3))
    
render_test_case("qa_render_fixed.png", create_simple_body)
