import bmesh
import math
from mathutils import Vector
from ..utils.units import cm_to_m
from .cutouts_and_vents import apply_feature

def apply_universal_accessories(bm: bmesh.types.BMesh, props, layout_meta: dict) -> None:
    """
    Applies modular accessories:
    1) Round / square exhaust tips (auto-aligned to rear diffuser or bumper underside)
    2) Style-matched rear spoilers / wings
    3) Front grille, hood scoop (hood scoop), and side mirrors
    4) Roof rack rails for SUV / Pickup
    All welded seamlessly to the body for 3D printing and fully parametric in mm.
    """
    width = cm_to_m(props.width_cm)
    height = cm_to_m(props.height_cm)
    length = cm_to_m(props.length_cm)
    half_w = layout_meta['half_w']
    rear_bumper_y = layout_meta['rear_bumper_y']
    front_bumper_y = layout_meta['front_bumper_y']
    z_bottom = layout_meta['z_bottom']
    
    # 1. Exhaust System (Çift/tek yuvarlak ve köşeli egzoz çıkışları - tampon/difüzör hizalı)
    if props.exhaust_style != 'NONE':
        ex_z = z_bottom + height * 0.22
        y_pos = rear_bumper_y - 0.005
        
        if props.exhaust_style == 'SINGLE_ROUND':
            apply_feature(bm, Vector((0.0, y_pos, ex_z)), Vector((0.03, 0.02, 0.03)), props.exhaust_mode, 'EXHAUST_SINGLE_ROUND')
        elif props.exhaust_style == 'DUAL_ROUND':
            apply_feature(bm, Vector((-width * 0.16, y_pos, ex_z)), Vector((0.022, 0.02, 0.022)), props.exhaust_mode, 'EXHAUST_DUAL_L')
            apply_feature(bm, Vector((width * 0.16, y_pos, ex_z)), Vector((0.022, 0.02, 0.022)), props.exhaust_mode, 'EXHAUST_DUAL_R')
        elif props.exhaust_style == 'QUAD_SPORT':
            apply_feature(bm, Vector((-width * 0.26, y_pos, ex_z)), Vector((0.016, 0.02, 0.016)), props.exhaust_mode, 'EXHAUST_Q1')
            apply_feature(bm, Vector((-width * 0.14, y_pos, ex_z)), Vector((0.016, 0.02, 0.016)), props.exhaust_mode, 'EXHAUST_Q2')
            apply_feature(bm, Vector((width * 0.14, y_pos, ex_z)), Vector((0.016, 0.02, 0.016)), props.exhaust_mode, 'EXHAUST_Q3')
            apply_feature(bm, Vector((width * 0.26, y_pos, ex_z)), Vector((0.016, 0.02, 0.016)), props.exhaust_mode, 'EXHAUST_Q4')
        elif props.exhaust_style == 'SQUARE_SINGLE':
            apply_feature(bm, Vector((0.0, y_pos, ex_z)), Vector((0.07, 0.02, 0.025)), props.exhaust_mode, 'EXHAUST_SQUARE_SINGLE')
        elif props.exhaust_style == 'SQUARE_DUAL':
            apply_feature(bm, Vector((-width * 0.18, y_pos, ex_z)), Vector((0.045, 0.02, 0.022)), props.exhaust_mode, 'EXHAUST_SQ_L')
            apply_feature(bm, Vector((width * 0.18, y_pos, ex_z)), Vector((0.045, 0.02, 0.022)), props.exhaust_mode, 'EXHAUST_SQ_R')
        elif props.exhaust_style == 'SIDE_PIPES':
            apply_feature(bm, Vector((-half_w - 0.005, 0.0, z_bottom + height * 0.18)), Vector((0.02, width * 0.45, 0.02)), props.exhaust_mode, 'SIDE_PIPE_L')
            apply_feature(bm, Vector((half_w + 0.005, 0.0, z_bottom + height * 0.18)), Vector((0.02, width * 0.45, 0.02)), props.exhaust_mode, 'SIDE_PIPE_R')

    # 2. Rear Spoiler / Wing (Araç tarzına uyumlu arka spoiler/kanat)
    if props.spoiler_type != 'NONE':
        spoiler_y = rear_bumper_y + 0.02
        spoiler_z = z_bottom + height * 0.78
        
        if props.spoiler_type == 'LIP_SUBTLE':
            apply_feature(bm, Vector((0.0, spoiler_y, spoiler_z)), Vector((width * 0.48, 0.03, 0.015)), 'VISUAL_ONLY', 'SPOILER_LIP')
        elif props.spoiler_type == 'GT_WING':
            # Wing blade & 2 support struts for 3D print strength
            apply_feature(bm, Vector((0.0, spoiler_y - 0.02, spoiler_z + 0.04)), Vector((width * 0.5, 0.06, 0.012)), 'VISUAL_ONLY', 'GT_BLADE')
            apply_feature(bm, Vector((-width * 0.25, spoiler_y - 0.02, spoiler_z + 0.02)), Vector((0.012, 0.02, 0.025)), 'VISUAL_ONLY', 'GT_STRUT_L')
            apply_feature(bm, Vector((width * 0.25, spoiler_y - 0.02, spoiler_z + 0.02)), Vector((0.012, 0.02, 0.025)), 'VISUAL_ONLY', 'GT_STRUT_R')
        elif props.spoiler_type == 'DUCKTAIL':
            apply_feature(bm, Vector((0.0, spoiler_y, spoiler_z - 0.01)), Vector((width * 0.49, 0.045, 0.03)), 'VISUAL_ONLY', 'SPOILER_DUCKTAIL')
        elif props.spoiler_type == 'ROOF_SPOILER':
            apply_feature(bm, Vector((0.0, rear_bumper_y + length * 0.12, z_bottom + height * 0.88)), Vector((width * 0.48, 0.07, 0.018)), 'VISUAL_ONLY', 'ROOF_SPOILER')

    # 3. Front Grille, Hood Scoop & Side Mirrors (Ön panjur, kaput hava girişi ve yan aynalar)
    if props.front_grille_style != 'NONE':
        grille_y = front_bumper_y - 0.002
        grille_z = z_bottom + height * 0.35
        grille_w = width * 0.42
        grille_h = height * 0.22
        
        if props.front_grille_style == 'HONEYCOMB':
            apply_feature(bm, Vector((0.0, grille_y, grille_z)), Vector((grille_w, 0.01, grille_h)), props.front_grille_mode, 'GRILLE_HONEYCOMB')
        elif props.front_grille_style == 'VERTICAL_SLATS':
            apply_feature(bm, Vector((0.0, grille_y, grille_z)), Vector((grille_w, 0.01, grille_h)), props.front_grille_mode, 'GRILLE_SLATS')
        elif props.front_grille_style == 'HORIZONTAL_EV':
            apply_feature(bm, Vector((0.0, grille_y, grille_z)), Vector((grille_w * 1.05, 0.008, grille_h * 0.9)), 'VISUAL_ONLY', 'GRILLE_EV')

    if props.hood_scoop_style != 'NONE':
        scoop_y = front_bumper_y + length * 0.22
        scoop_z = z_bottom + height * 0.72
        
        if props.hood_scoop_style == 'TURBO_SCOOP':
            apply_feature(bm, Vector((0.0, scoop_y, scoop_z)), Vector((width * 0.22, length * 0.18, 0.025)), props.hood_scoop_mode, 'HOOD_TURBO')
        elif props.hood_scoop_style == 'DUAL_VENTS':
            apply_feature(bm, Vector((-width * 0.12, scoop_y, scoop_z - 0.005)), Vector((width * 0.1, length * 0.12, 0.018)), props.hood_scoop_mode, 'HOOD_VENT_L')
            apply_feature(bm, Vector((width * 0.12, scoop_y, scoop_z - 0.005)), Vector((width * 0.1, length * 0.12, 0.018)), props.hood_scoop_mode, 'HOOD_VENT_R')
        elif props.hood_scoop_style == 'SUPERCHARGER':
            apply_feature(bm, Vector((0.0, scoop_y, scoop_z + 0.01)), Vector((width * 0.25, length * 0.22, 0.05)), 'VISUAL_ONLY', 'SUPERCHARGER_BLOWER')

    if props.side_mirrors_enabled:
        mirror_y = layout_meta['front_axle_y'] - 0.04
        mirror_z = z_bottom + height * 0.62
        apply_feature(bm, Vector((-half_w - 0.012, mirror_y, mirror_z)), Vector((0.018, 0.032, 0.022)), 'VISUAL_ONLY', 'MIRROR_L')
        apply_feature(bm, Vector((half_w + 0.012, mirror_y, mirror_z)), Vector((0.018, 0.032, 0.022)), 'VISUAL_ONLY', 'MIRROR_R')

    if props.door_handles_enabled:
        handle_y = layout_meta['front_axle_y'] - length * 0.08
        handle_z = z_bottom + height * 0.52
        apply_feature(bm, Vector((-half_w - 0.002, handle_y, handle_z)), Vector((0.008, 0.03, 0.01), 'VISUAL_ONLY', 'HANDLE_L'))
        apply_feature(bm, Vector((half_w + 0.002, handle_y, handle_z)), Vector((0.008, 0.03, 0.01), 'VISUAL_ONLY', 'HANDLE_R'))

    # 4. SUV / Pickup Roof Rails (SUV/Pickup için tavan portbagaj rayları)
    if props.roof_rails_enabled:
        rail_y_start = -length * 0.25
        rail_y_end = length * 0.28
        rail_z = z_bottom + height * 0.89
        rail_x_offset = half_w * 0.72
        
        # Left & Right Longitudinal Rails
        rail_len = rail_y_end - rail_y_start
        rail_mid_y = (rail_y_start + rail_y_end) * 0.5
        apply_feature(bm, Vector((-rail_x_offset, rail_mid_y, rail_z)), Vector((0.015, rail_len * 0.5, 0.015)), 'VISUAL_ONLY', 'ROOF_RAIL_L')
        apply_feature(bm, Vector((rail_x_offset, rail_mid_y, rail_z)), Vector((0.015, rail_len * 0.5, 0.015)), 'VISUAL_ONLY', 'ROOF_RAIL_R')
        
        if props.roof_rack_crossbars:
            # Front and Rear Crossbars spanning across roof
            cross_width = rail_x_offset * 2.0
            apply_feature(bm, Vector((0.0, rail_y_start + 0.05, rail_z - 0.002)), Vector((cross_width * 0.5, 0.012, 0.01)), 'VISUAL_ONLY', 'CROSSBAR_FRONT')
            apply_feature(bm, Vector((0.0, rail_y_end - 0.05, rail_z - 0.002)), Vector((cross_width * 0.5, 0.012, 0.01)), 'VISUAL_ONLY', 'CROSSBAR_REAR')

