import bmesh
import math
from mathutils import Vector
from ...utils.units import cm_to_m
from ..cutouts_and_vents import apply_feature
from ..accessories import apply_universal_accessories

def build_muscle_profile(bm: bmesh.types.BMesh, props) -> dict:
    """
    Constructs Classic Muscle Car body shell with long aggressive wide hood,
    prominent rear shoulder flare, coke-bottle waistline curve, and classic stance.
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

    # --- MUSCLE CAR SPECIFIC GEOMETRY ENHANCEMENTS ---
    # 1. Wide Long Hood & Coke-Bottle Waistline (tapering cabin/doors inward, flaring rear fenders)
    for v in bm.verts:
        y_rel = v.co.y
        # Cabin area (between axles) gets a narrower waist for aggressive coke-bottle muscle stance
        if rear_axle_y <= y_rel <= front_axle_y:
            t = (y_rel - rear_axle_y) / (front_axle_y - rear_axle_y) if front_axle_y != rear_axle_y else 0.5
            # Waist inward pinch
            if abs(v.co.x) > half_w * 0.5 and v.co.z > z_bottom + height * 0.35:
                v.co.x *= 0.88
        # Rear shoulder flare (prominent muscle haunches over rear wheels)
        elif rear_axle_y - 0.08 <= y_rel <= rear_axle_y + 0.12:
            if abs(v.co.x) > half_w * 0.55:
                v.co.x *= 1.22
                if v.co.z > z_bottom + height * 0.4:
                    v.co.z += 0.015 # Elevated shoulder crease

    # 2. Aggressive Front Hood Power Bulge / Widened Flat Nose
    for v in bm.verts:
        if y_rel > front_axle_y - 0.05:
            if abs(v.co.x) < half_w * 0.6 and v.co.z > z_bottom + height * 0.5:
                v.co.z += 0.025 # Power dome on hood

    # Supercharger / Blower protruding from hood center
    apply_feature(bm, Vector((0.0, front_axle_y + (front_bumper_y - front_axle_y) * 0.4, z_bottom + height * 0.78)), Vector((width * 0.28, 0.14, 0.09)), 'VISUAL_ONLY', 'BLOWER')

    apply_universal_accessories(bm, props, {'half_w': half_w, 'rear_bumper_y': rear_bumper_y, 'front_bumper_y': front_bumper_y, 'z_bottom': z_bottom, 'front_axle_y': front_axle_y})

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    
    return {
        'rear_axle_y': rear_axle_y, 'front_axle_y': front_axle_y,
        'rear_bumper_y': rear_bumper_y, 'front_bumper_y': front_bumper_y,
        'half_w': half_w, 'z_bottom': z_bottom, 'z_roof': z_roof
    }
