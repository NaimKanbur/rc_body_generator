import bmesh
import math
from mathutils import Vector
from ...utils.units import cm_to_m
from ..cutouts_and_vents import apply_feature

def build_ultrasport_profile(bm: bmesh.types.BMesh, props) -> dict:
    """
    Constructs aggressive Ultra Sport Hypercar / Track shell with open arch louvers, GT wing, and canards.
    """
    length = cm_to_m(props.length_cm)
    width = cm_to_m(props.width_cm)
    height = cm_to_m(props.height_cm) * 0.75 # Very low hypercar stance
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

    # Hypercar wedge shape
    for v in bm.verts:
        if v.co.y > front_axle_y:
            factor = (v.co.y - front_axle_y) / max(0.001, (front_bumper_y - front_axle_y))
            v.co.z -= factor * 0.03

    # Aero Canards
    if props.ultrasport_aero_canards_enabled:
        apply_feature(bm, Vector((-half_w - 0.005, front_bumper_y - 0.04, z_bottom + height * 0.3)), Vector((0.02, 0.04, 0.015)), 'VISUAL_ONLY', 'CANARD')
        apply_feature(bm, Vector((half_w + 0.005, front_bumper_y - 0.04, z_bottom + height * 0.3)), Vector((0.02, 0.04, 0.015)), 'VISUAL_ONLY', 'CANARD')

    # Roof Scoop & GT Wing
    if props.ultrasport_roof_scoop_enabled:
        apply_feature(bm, Vector((0.0, front_axle_y, z_roof - 0.01)), Vector((width * 0.25, 0.08, 0.02)), props.ultrasport_roof_scoop_mode, 'ROOF_SCOOP')

    if props.ultrasport_wing_type != 'NONE':
        apply_feature(bm, Vector((0.0, rear_bumper_y + 0.02, z_roof + 0.02)), Vector((width * 0.95, 0.06, 0.035)), 'VISUAL_ONLY', 'GT_WING')

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    
    return {
        'rear_axle_y': rear_axle_y, 'front_axle_y': front_axle_y,
        'rear_bumper_y': rear_bumper_y, 'front_bumper_y': front_bumper_y,
        'half_w': half_w, 'z_bottom': z_bottom, 'z_roof': z_roof
    }
