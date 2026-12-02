import bmesh
import math
from mathutils import Vector
from ...utils.units import cm_to_m
from ..cutouts_and_vents import apply_feature

def build_daily_profile(bm: bmesh.types.BMesh, props) -> dict:
    """
    Constructs Daily Hatchback / Sedan body shell with door panel lines, mirror caps, and clean grille.
    """
    length = cm_to_m(props.length_cm)
    width = cm_to_m(props.width_cm)
    height = cm_to_m(props.height_cm)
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

    # Hatchback or Sedan profile adjustment
    if props.daily_body_variant == 'HATCHBACK':
        for v in bm.verts:
            if v.co.y < rear_axle_y:
                v.co.z -= 0.02 # Steeper hatch rear

    # Grille
    apply_feature(bm, Vector((0.0, front_bumper_y, z_bottom + height * 0.35)), Vector((width * 0.45, 0.01, height * 0.22)), props.daily_grille_mode, 'GRILLE')

    # Door lines & Mirror caps
    if props.daily_door_lines_enabled:
        apply_feature(bm, Vector((-half_w, 0.0, z_bottom + height * 0.5)), Vector((0.01, wheelbase * 0.7, height * 0.6)), 'VISUAL_ONLY', 'DOOR_LINE')
        apply_feature(bm, Vector((half_w, 0.0, z_bottom + height * 0.5)), Vector((0.01, wheelbase * 0.7, height * 0.6)), 'VISUAL_ONLY', 'DOOR_LINE')

    if props.daily_mirror_caps_enabled:
        apply_feature(bm, Vector((-half_w - 0.01, front_axle_y - 0.05, z_bottom + height * 0.65)), Vector((0.02, 0.03, 0.025)), 'VISUAL_ONLY', 'MIRROR')
        apply_feature(bm, Vector((half_w + 0.01, front_axle_y - 0.05, z_bottom + height * 0.65)), Vector((0.02, 0.03, 0.025)), 'VISUAL_ONLY', 'MIRROR')

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    
    return {
        'rear_axle_y': rear_axle_y, 'front_axle_y': front_axle_y,
        'rear_bumper_y': rear_bumper_y, 'front_bumper_y': front_bumper_y,
        'half_w': half_w, 'z_bottom': z_bottom, 'z_roof': z_roof
    }
