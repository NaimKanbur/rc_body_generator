import bmesh
import math
from mathutils import Vector
from ..utils.units import cm_to_m

def apply_wheel_arch_and_layout(bm: bmesh.types.BMesh, props, layout_meta: dict) -> None:
    """
    Applies wheel arches for multi-axle configurations (2, 3, 4, 6 wheels)
    and handles unused wheel regions (Smooth wall or Aesthetic panel) for 2WD.
    """
    wheel_count = props.wheel_count
    active_axle = props.active_axle_2wheel
    unused_mode = props.unused_wheel_arch_mode
    
    wheel_diameter = cm_to_m(props.wheel_diameter_cm)
    wheel_width = cm_to_m(props.wheel_width_cm)
    arch_clearance = cm_to_m(props.arch_clearance_cm)
    arch_radius = (wheel_diameter * 0.5) + arch_clearance
    
    rear_y = layout_meta['rear_axle_y']
    front_y = layout_meta['front_axle_y']
    half_w = layout_meta['half_w']
    z_bottom = layout_meta['z_bottom']
    
    active_y_list = []
    inactive_y_list = []
    
    if wheel_count == '6':
        mid_y = (rear_y + front_y) * 0.5
        active_y_list = [rear_y, mid_y, front_y]
    elif wheel_count == '4':
        active_y_list = [rear_y, front_y]
    elif wheel_count == '3':
        active_y_list = [front_y, rear_y]
    else:  # '2'
        if active_axle == 'REAR':
            active_y_list = [rear_y]
            inactive_y_list = [front_y]
        else:
            active_y_list = [front_y]
            inactive_y_list = [rear_y]
            
    for y_center in active_y_list:
        _create_wheel_arch_cutout(bm, y_center, arch_radius, half_w, z_bottom, wheel_width)
        
    if wheel_count == '2':
        for y_center in inactive_y_list:
            if unused_mode == 'AESTHETIC_PANEL':
                _create_aesthetic_fender_panel(bm, y_center, arch_radius, half_w, z_bottom)

def _create_wheel_arch_cutout(bm: bmesh.types.BMesh, y_center: float, radius: float, half_w: float, z_bottom: float, width: float) -> None:
    for v in bm.verts:
        dist_y = abs(v.co.y - y_center)
        if dist_y < radius * 1.2:
            if abs(v.co.x) > half_w * 0.8:
                dy = v.co.y - y_center
                dz = v.co.z - z_bottom
                r_val = math.sqrt(dy*dy + dz*dz)
                if r_val < radius * 1.1:
                    push_factor = max(0.0, 1.0 - (r_val / radius))
                    if v.co.x > 0:
                        v.co.x -= push_factor * 0.015
                    else:
                        v.co.x += push_factor * 0.015

def _create_aesthetic_fender_panel(bm: bmesh.types.BMesh, y_center: float, radius: float, half_w: float, z_bottom: float) -> None:
    for v in bm.verts:
        dist_y = abs(v.co.y - y_center)
        if dist_y < radius * 1.1:
            if abs(v.co.x) > half_w * 0.85:
                dy = v.co.y - y_center
                dz = v.co.z - z_bottom
                r_val = math.sqrt(dy*dy + dz*dz)
                if r_val < radius * 1.0:
                    bulge_factor = max(0.0, 1.0 - (r_val / radius))
                    if v.co.x > 0:
                        v.co.x += bulge_factor * 0.008
                    else:
                        v.co.x -= bulge_factor * 0.008
