import bpy
import bmesh
import sys
import os

# Add parent directory to path to allow absolute imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.units import cm_to_m
from geometry.loft_engine import build_loft_rc_body
from geometry.styles.suv import build_suv_profile
from geometry.styles.offroad import build_offroad_profile
from geometry.styles.sporty import build_sporty_profile
from geometry.styles.daily import build_daily_profile
from geometry.styles.ultrasport import build_ultrasport_profile
from geometry.styles.pickup import build_pickup_profile
from geometry.styles.muscle import build_muscle_profile
from geometry.styles.buggy import build_buggy_profile
from geometry.wheel_layout import apply_wheel_arch_and_layout
from geometry.accessories import apply_universal_accessories

def generate_rc_body(context, props) -> bpy.types.Object:
    """
    Kesit Tabanlı Lofting RC Kep Motorunu ve Tekerlek Üreticisini çalıştırır.
    Sahnede gerçek RC kep kabuğu, 4/6 adet silindirik tekerlek ve sıfır boşluklu aksesuarlar üretir.
    """
    collection_name = "RC_Body_Output"
    
    coll = bpy.data.collections.get(collection_name)
    if not coll:
        coll = bpy.data.collections.new(collection_name)
        context.scene.collection.children.link(coll)
    
    for obj in list(coll.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
        
    mesh = bpy.data.meshes.new("RC_Body_Mesh")
    obj = bpy.data.objects.new("RC_Body_Car", mesh)
    coll.objects.link(obj)
    
    bm = bmesh.new()
    
    # 1. Kesit Tabanlı Lofting Motorunu Çağır
    layout_meta = build_loft_rc_body(bm, props)
        
    # 2. Tekerlek Kemerleri ve Düzenini Uygula
    apply_wheel_arch_and_layout(bm, props, layout_meta)
    
    # 3. Evrensel Aksesuarları Ekle
    apply_universal_accessories(bm, props, layout_meta)
    
    # 4. 3D Baskı İçin Et Kalınlığı (Solidify)
    wall_thickness = cm_to_m(props.wall_thickness_cm)
    geom_faces = list(bm.faces)
    bmesh.ops.solidify(bm, geom=geom_faces, thickness=-wall_thickness)
    
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    
    for p in mesh.polygons:
        p.use_smooth = True
        
    # 5. 4 veya 6 Adet Silindirik Lastik/Jant Önizleme Mesh'i Üret (RC_Wheel_FL, FR, RL, RR)
    wheel_dia = cm_to_m(props.wheel_diameter_cm)
    wheel_width = cm_to_m(props.wheel_width_cm)
    wheelbase = cm_to_m(props.wheelbase_cm)
    
    # Track width'i props'tan al (Görsel tutarsızlığı gidermek için)
    front_track = cm_to_m(props.front_track_width_cm) * 0.5
    rear_track = cm_to_m(props.rear_track_width_cm) * 0.5
    
    z_wheel = layout_meta['z_bottom'] + wheel_dia * 0.5
    
    rear_y = layout_meta['rear_axle_y']
    front_y = layout_meta['front_axle_y']
    
    wheel_specs = [
        ("RC_Wheel_RL", (-rear_track, rear_y, z_wheel)),
        ("RC_Wheel_RR", (rear_track, rear_y, z_wheel)),
        ("RC_Wheel_FL", (-front_track, front_y, z_wheel)),
        ("RC_Wheel_FR", (front_track, front_y, z_wheel))
    ]
    
    if props.wheel_count == '6':
        mid_y = (rear_y + front_y) * 0.5
        wheel_specs.extend([
            ("RC_Wheel_ML", (-rear_track, mid_y, z_wheel)),
            ("RC_Wheel_MR", (rear_track, mid_y, z_wheel))
        ])
        
    for w_name, w_loc in wheel_specs:
        bpy.ops.mesh.primitive_cylinder_add(radius=wheel_dia * 0.5, depth=wheel_width, location=w_loc)
        w_obj = context.active_object
        w_obj.name = w_name
        w_obj.rotation_euler.y = 1.57079 # Dikey silindiri tekerlek pozisyonuna getir
        
        # Koleksiyona bağla
        for c in w_obj.users_collection:
            c.objects.unlink(w_obj)
        coll.objects.link(w_obj)
        
        # Lastik Siyah Materyali
        t_mat = bpy.data.materials.new(name="Mat_Tire")
        t_mat.use_nodes = True
        bsdf_t = t_mat.node_tree.nodes.get("Principled BSDF")
        if bsdf_t:
            bsdf_t.inputs['Base Color'].default_value = (0.05, 0.05, 0.05, 1.0)
            bsdf_t.inputs['Roughness'].default_value = 0.85
        w_obj.data.materials.append(t_mat)

    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    context.view_layer.objects.active = obj
    
    return obj

