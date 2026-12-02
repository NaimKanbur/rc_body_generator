import bmesh
import math
from mathutils import Vector
from ...utils.units import cm_to_m
from ..cutouts_and_vents import apply_feature

def build_sporty_profile(bm: bmesh.types.BMesh, props) -> dict:
    """
    Constructs sleek Sporty Coupe / Sedan body shell with low stance, spoiler, splitter, and scoops.
    """
    length = cm_to_m(props.length_cm)
    width = cm_to_m(props.width_cm)
    height = cm_to_m(props.height_cm) * 0.85 # Lower sporty stance
    ground_clearance = cm_to_m(props.ground_clearance_cm)
    
    front_overhang = cm_to_m(props.front_overhang_cm)
    rear_overhang = cm_to_m(props.rear_overhang_cm)
    wheelbase = cm_to_m(props.wheelbase_cm)
    
    half_w = width * 0.5
    z_bottom = ground_clearance
    z_roof = z_bottom + height
    
    rear_axle_y = -wheelbase * 0.5
    front_axle_y = wheelbase * 0.5
    front_bumper_y = front_axle_y + front_overhang
    rear_bumper_y = rear_axle_y - rear_overhang
    
    geom = bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= width
        v.co.y *= length
        v.co.z *= height
        
    for v in bm.verts:
        v.co.z += height * 0.5 + ground_clearance
        mid_y = (front_bumper_y + rear_bumper_y) * 0.5
        v.co.y = (v.co.y - 0.5) * (front_bumper_y - rear_bumper_y) + mid_y

    # Aerodynamic sloped sporty roofline
    for v in bm.verts:
        if v.co.y > rear_axle_y and v.co.y < front_axle_y:
            if v.co.z > z_bottom + height * 0.5:
                v.co.z -= 0.015

    # Splitter & Diffuser
    if props.sporty_front_splitter_enabled:
        apply_feature(bm, Vector((0.0, front_bumper_y + 0.01, z_bottom)), Vector((width * 0.9, 0.03, 0.01)), 'VISUAL_ONLY', 'SPLITTER')

    if props.sporty_rear_diffuser_enabled:
        apply_feature(bm, Vector((0.0, rear_bumper_y - 0.01, z_bottom + 0.01)), Vector((width * 0.8, 0.03, 0.02)), 'VISUAL_ONLY', 'DIFFUSER')

    # Spoiler
    if props.sporty_spoiler_type != 'NONE':
        apply_feature(bm, Vector((0.0, rear_bumper_y + 0.01, z_roof - 0.01)), Vector((width * 0.9, 0.04, 0.03)), 'VISUAL_ONLY', 'SPOILER')

    # Hood Scoops & Side Vents
    if props.sporty_hood_scoops_enabled:
        apply_feature(bm, Vector((0.0, front_axle_y + 0.05, z_bottom + height * 0.6)), Vector((width * 0.3, 0.06, 0.01)), props.sporty_hood_scoop_mode, 'HOOD_SCOOP')

    if props.sporty_side_vents_enabled:
        apply_feature(bm, Vector((-half_w, 0.0, z_bottom + height * 0.4)), Vector((0.01, 0.1, 0.04)), props.sporty_side_vent_mode, 'SIDE_VENT')
        apply_feature(bm, Vector((half_w, 0.0, z_bottom + height * 0.4)), Vector((0.01, 0.1, 0.04)), props.sporty_side_vent_mode, 'SIDE_VENT')

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    
    return {
        'rear_axle_y': rear_axle_y, 'front_axle_y': front_axle_y,
        'rear_bumper_y': rear_bumper_y, 'front_bumper_y': front_bumper_y,
        'half_w': half_w, 'z_bottom': z_bottom, 'z_roof': z_roof
    }
