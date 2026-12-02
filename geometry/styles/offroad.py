import bmesh
import math
from mathutils import Vector
from ...utils.units import cm_to_m
from ..cutouts_and_vents import apply_feature

def build_offroad_profile(bm: bmesh.types.BMesh, props) -> dict:
    """
    Constructs rugged Off-Road Truck / Crawler body shell with fender flares, snorkel, winch bumper, and roof rack.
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

    # Off-Road chunky boxy shape
    flare_w = cm_to_m(props.offroad_fender_flare_width_cm)
    for v in bm.verts:
        if abs(v.co.x) > half_w * 0.8:
            v.co.x += flare_w if v.co.x > 0 else -flare_w

    # Snorkel
    if props.offroad_snorkel_enabled:
        snorkel_x = -half_w - 0.01 if props.offroad_snorkel_side == 'LEFT' else half_w + 0.01
        apply_feature(bm, Vector((snorkel_x, front_axle_y - 0.02, z_bottom + height * 0.7)), Vector((0.02, 0.02, 0.15)), 'VISUAL_ONLY', 'SNORKEL')

    # Winch Bumper
    if props.offroad_winch_bumper_enabled:
        apply_feature(bm, Vector((0.0, front_bumper_y, z_bottom + height * 0.3)), Vector((width * 0.4, 0.02, 0.1)), props.offroad_winch_mode, 'WINCH')

    # Roof Rack & Spare Wheel
    if props.offroad_roof_rack_enabled:
        apply_feature(bm, Vector((0.0, 0.0, z_roof + 0.01)), Vector((width * 0.7, length * 0.5, 0.02)), 'VISUAL_ONLY', 'ROOF_RACK')

    if props.offroad_spare_wheel_mount:
        apply_feature(bm, Vector((0.0, rear_bumper_y + 0.01, z_bottom + height * 0.5)), Vector((width * 0.3, 0.02, height * 0.3)), 'VISUAL_ONLY', 'SPARE_WHEEL')

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    
    return {
        'rear_axle_y': rear_axle_y, 'front_axle_y': front_axle_y,
        'rear_bumper_y': rear_bumper_y, 'front_bumper_y': front_bumper_y,
        'half_w': half_w + flare_w, 'z_bottom': z_bottom, 'z_roof': z_roof
    }
