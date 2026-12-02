import bmesh
import math
from mathutils import Vector
from ...utils.units import cm_to_m
from ..cutouts_and_vents import apply_feature
from ..accessories import apply_universal_accessories

def build_pickup_profile(bm: bmesh.types.BMesh, props) -> dict:
    """
    Constructs Pickup Truck body shell with open/closed cargo bed, roll-bar, and tailgate.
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

    # Pickup truck bed recess in rear half
    for v in bm.verts:
        if v.co.y < rear_axle_y + 0.05:
            if v.co.z > z_bottom + height * 0.5:
                v.co.z -= height * 0.35 # Cargo bed cavity

    # Roll-bar behind cab
    apply_feature(bm, Vector((0.0, rear_axle_y, z_roof)), Vector((width * 0.9, 0.04, 0.12)), 'VISUAL_ONLY', 'ROLLBAR')

    apply_universal_accessories(bm, props, {'half_w': half_w, 'rear_bumper_y': rear_bumper_y, 'front_bumper_y': front_bumper_y, 'z_bottom': z_bottom, 'front_axle_y': front_axle_y})

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    
    return {
        'rear_axle_y': rear_axle_y, 'front_axle_y': front_axle_y,
        'rear_bumper_y': rear_bumper_y, 'front_bumper_y': front_bumper_y,
        'half_w': half_w, 'z_bottom': z_bottom, 'z_roof': z_roof
    }
