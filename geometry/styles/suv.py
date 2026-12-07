import bmesh
import math
from mathutils import Vector
from rc_body_generator.utils.units import cm_to_m
from rc_body_generator.geometry.cutouts_and_vents import apply_feature

def build_suv_profile(bm: bmesh.types.BMesh, props) -> dict:
    """
    Constructs the base SUV body shell using bmesh,
    and applies parametric SUV customization details (hood style, grille, headlights, vents, roof rails, spoiler).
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
    
    # Base cube creation & scaling
    geom = bmesh.ops.create_cube(bm, size=1.0)
    
    for v in bm.verts:
        v.co.x *= width
        v.co.y *= length
        v.co.z *= height
        
    for v in bm.verts:
        v.co.z += height * 0.5 + ground_clearance
        mid_y = (front_bumper_y + rear_bumper_y) * 0.5
        v.co.y = (v.co.y - 0.5) * (front_bumper_y - rear_bumper_y) + mid_y

    # SUV Profile Shaping
    for v in bm.verts:
        y_rel = v.co.y
        if y_rel > front_axle_y:
            factor = (front_bumper_y - y_rel) / max(0.001, (front_bumper_y - front_axle_y))
            if v.co.z > z_bottom + height * 0.3:
                v.co.z = z_bottom + height * 0.5 - factor * 0.02
        elif y_rel < rear_axle_y:
            factor = (y_rel - rear_bumper_y) / max(0.001, (rear_axle_y - rear_bumper_y))
            if v.co.z > z_bottom + height * 0.4:
                v.co.z = z_bottom + height * 0.7 + factor * 0.05

    # ==================== SUV Customization & Details ====================
    
    # 1. Hood Form Adjustments & Vents
    if props.suv_hood_style == 'POWER_DOME':
        for v in bm.verts:
            if front_axle_y < v.co.y < front_bumper_y - 0.02:
                if abs(v.co.x) < half_w * 0.45:
                    if v.co.z > z_bottom + height * 0.5:
                        v.co.z += 0.008
    elif props.suv_hood_style == 'VENTED':
        hood_vent_center = Vector((0.0, front_axle_y + (front_bumper_y - front_axle_y) * 0.5, z_bottom + height * 0.68))
        hood_vent_size = Vector((width * 0.35, 0.04, 0.015))
        apply_feature(bm, hood_vent_center, hood_vent_size, props.suv_hood_vent_mode, 'HOOD_VENT')

    # 2. Front Grille
    if props.suv_grille_enabled:
        grille_center = Vector((0.0, front_bumper_y, z_bottom + height * 0.38))
        grille_size = Vector((width * 0.5, 0.01, height * 0.28))
        apply_feature(bm, grille_center, grille_size, props.suv_grille_mode, 'GRILLE')

    # 3. Headlights & LED Bar
    headlight_y = front_bumper_y - 0.005
    z_hl = z_bottom + height * 0.45
    x_offset = half_w * 0.65
    
    hl_size = Vector((width * 0.22, 0.015, 0.06)) if props.suv_headlight_style == 'SLIM_LED' else Vector((width * 0.25, 0.018, 0.09))
    
    apply_feature(bm, Vector((-x_offset, headlight_y, z_hl)), hl_size, props.suv_headlight_mode, 'HEADLIGHT')
    apply_feature(bm, Vector((x_offset, headlight_y, z_hl)), hl_size, props.suv_headlight_mode, 'HEADLIGHT')

    if props.suv_led_bar_enabled:
        led_bar_center = Vector((0.0, front_axle_y + 0.02, z_roof - 0.01))
        led_bar_size = Vector((width * 0.4, 0.03, 0.015))
        apply_feature(bm, led_bar_center, led_bar_size, 'VISUAL_ONLY', 'LED_BAR')

    # 4. Bumper & Side Vents
    if props.suv_bumper_vents_enabled:
        side_vent_y = front_axle_y + (front_bumper_y - front_axle_y) * 0.5
        side_vent_size = Vector((0.02, 0.08, 0.04))
        apply_feature(bm, Vector((-half_w + 0.01, side_vent_y, z_bottom + height * 0.2)), side_vent_size, props.suv_bumper_vent_mode, 'SIDE_VENT')
        apply_feature(bm, Vector((half_w - 0.01, side_vent_y, z_bottom + height * 0.2)), side_vent_size, props.suv_bumper_vent_mode, 'SIDE_VENT')

    # 5. Roof Rails & Spoiler
    if props.suv_roof_rails_enabled:
        rail_x = half_w * 0.6
        for v in bm.verts:
            if rear_axle_y < v.co.y < front_axle_y:
                if abs(v.co.x - rail_x) < 0.01 or abs(v.co.x + rail_x) < 0.01:
                    if abs(v.co.z - z_roof) < 0.02:
                        v.co.z += 0.008

    if props.suv_roof_spoiler_enabled:
        for v in bm.verts:
            if v.co.y < rear_bumper_y + 0.03:
                if v.co.z > z_bottom + height * 0.75:
                    v.co.y -= 0.015
                    v.co.z += 0.01

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    
    return {
        'rear_axle_y': rear_axle_y,
        'front_axle_y': front_axle_y,
        'rear_bumper_y': rear_bumper_y,
        'front_bumper_y': front_bumper_y,
        'half_w': half_w,
        'z_bottom': z_bottom,
        'z_roof': z_roof
    }

