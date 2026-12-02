import bpy
import bmesh
from ..utils.units import cm_to_m
from .styles.suv import build_suv_profile
from .styles.offroad import build_offroad_profile
from .styles.sporty import build_sporty_profile
from .styles.daily import build_daily_profile
from .styles.ultrasport import build_ultrasport_profile
from .styles.pickup import build_pickup_profile
from .styles.muscle import build_muscle_profile
from .styles.buggy import build_buggy_profile
from .wheel_layout import apply_wheel_arch_and_layout
from .accessories import apply_universal_accessories

def generate_rc_body(context, props) -> bpy.types.Object:
    """
    Main geometry generation function for RC Body Generator.
    Creates a manifold solid body shell, applies selected vehicle style, multi-axle wheel layouts,
    and universal accessories (exhaust, mirrors, sensors), placing it inside the 'RC_Body_Output' collection.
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
    
    style = props.body_style
    if style == 'SUV':
        layout_meta = build_suv_profile(bm, props)
    elif style == 'OFFROAD':
        layout_meta = build_offroad_profile(bm, props)
    elif style == 'SPORTY':
        layout_meta = build_sporty_profile(bm, props)
    elif style == 'DAILY':
        layout_meta = build_daily_profile(bm, props)
    elif style == 'ULTRA_SPORT':
        layout_meta = build_ultrasport_profile(bm, props)
    elif style == 'PICKUP':
        layout_meta = build_pickup_profile(bm, props)
    elif style == 'MUSCLE':
        layout_meta = build_muscle_profile(bm, props)
    elif style == 'BUGGY':
        layout_meta = build_buggy_profile(bm, props)
    else:
        layout_meta = build_suv_profile(bm, props)
        
    # Apply wheel arches and layout
    apply_wheel_arch_and_layout(bm, props, layout_meta)
    
    # Apply universal accessories (if style didn't already call it internally)
    if style not in ['PICKUP', 'MUSCLE', 'BUGGY']:
        apply_universal_accessories(bm, props, layout_meta)
    
    # Solidify / Wall thickness for 3D printing
    wall_thickness = cm_to_m(props.wall_thickness_cm)
    geom_faces = list(bm.faces)
    bmesh.ops.solidify(bm, geom=geom_faces, thickness=-wall_thickness)
    
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    
    for p in mesh.polygons:
        p.use_smooth = True
        
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    context.view_layer.objects.active = obj
    
    return obj
