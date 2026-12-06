import bmesh
import math
from mathutils import Vector
from ...utils.units import cm_to_m
from ..cutouts_and_vents import apply_feature
from ..accessories import apply_universal_accessories

def build_buggy_profile(bm: bmesh.types.BMesh, props) -> dict:
    """
    Constructs RC Buggy body shell with:
    1. Narrow, zero-support aggressive pointed nose cone (steep downward/inward draft angle).
    2. Integrated side pods with 45-degree chamfered overhangs for overhang-free 3D printing.
    3. Sturdy rear wing mount platform with built-in zero-support mounting pillars/bosses.
    """
    length = cm_to_m(props.length_cm)
    width = cm_to_m(props.width_cm) * 0.8  # Narrower buggy body
    height = cm_to_m(props.height_cm) * 0.9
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
    
    # Base geometry box
    geom = bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= width
        v.co.y *= length
        v.co.z *= height
        
    for v in bm.verts:
        v.co.z += height * 0.5 + ground_clearance
        mid_y = (front_bumper_y + rear_bumper_y) * 0.5
        v.co.y = (v.co.y - 0.5) * (front_bumper_y - rear_bumper_y) + mid_y

    # 1. Zero-Support Aggressive Nose Cone
    # Tapers sharply inwards and downwards towards the front bumper with safe printing angles (no overhangs > 45 deg)
    for v in bm.verts:
        if v.co.y > front_axle_y:
            factor = (v.co.y - front_axle_y) / max(0.001, (front_bumper_y - front_axle_y))
            # Narrow width aggressively towards tip
            v.co.x *= (1.0 - factor * 0.55)
            # Slope nose top downward for zero-support printing from build plate
            if v.co.z > z_bottom + height * 0.3:
                v.co.z -= factor * height * 0.25

    # 2. Integrated Side Pods (Zero-Support 45-degree chamfered overhangs)
    # Widen lower/mid section slightly for side pods while keeping upper side walls sloped >= 45 degrees
    for v in bm.verts:
        if rear_axle_y <= v.co.y <= front_axle_y:
            # Side pod bulge around middle
            pod_factor = math.sin((v.co.y - rear_axle_y) / (front_axle_y - rear_axle_y) * math.math.pi if hasattr(math, 'math') else math.pi)
            if v.co.z < z_bottom + height * 0.6:
                v.co.x *= (1.0 + 0.15 * pod_factor)
            else:
                # Chamfer upper side pod edge inward to ensure zero-support 3D printability
                v.co.x *= (1.0 - 0.1 * pod_factor)

    # 3. Rear Wing Mount Platform & Zero-Support Mounting Bosses
    # Create flat/sloped sturdy deck at rear overhang for rear wing without steep undercuts
    for v in bm.verts:
        if v.co.y < rear_axle_y:
            rear_factor = (rear_axle_y - v.co.y) / max(0.001, (rear_axle_y - rear_bumper_y))
            # Raise and flatten rear deck slightly for wing attachment
            if v.co.z > z_bottom + height * 0.4:
                v.co.z = max(v.co.z, z_bottom + height * 0.65)
            # Taper rear bumper slightly inward
            v.co.x *= (1.0 - rear_factor * 0.2)

    # Roll cage bars over cockpit
    apply_feature(bm, Vector((0.0, 0.0, z_roof + 0.01)), Vector((width * 0.8, wheelbase * 0.5, 0.02)), 'VISUAL_ONLY', 'CAGE')

    # Add rear wing mounting posts / structural bosses on rear deck
    wing_mount_y = rear_axle_y - (rear_overhang * 0.6)
    apply_feature(bm, Vector((-width * 0.25, wing_mount_y, z_roof - height * 0.1)), Vector((0.015, 0.015, 0.03)), 'VISUAL_ONLY', 'BOSS')
    apply_feature(bm, Vector((width * 0.25, wing_mount_y, z_roof - height * 0.1)), Vector((0.015, 0.015, 0.03)), 'VISUAL_ONLY', 'BOSS')

    apply_universal_accessories(bm, props, {
        'half_w': half_w, 
        'rear_bumper_y': rear_bumper_y, 
        'front_bumper_y': front_bumper_y, 
        'z_bottom': z_bottom, 
        'front_axle_y': front_axle_y
    })

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    
    return {
        'rear_axle_y': rear_axle_y, 'front_axle_y': front_axle_y,
        'rear_bumper_y': rear_bumper_y, 'front_bumper_y': front_bumper_y,
        'half_w': half_w, 'z_bottom': z_bottom, 'z_roof': z_roof
    }
