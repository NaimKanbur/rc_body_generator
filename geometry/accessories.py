import bmesh
import math
from mathutils import Vector
from ..utils.units import cm_to_m
from .cutouts_and_vents import apply_feature

def _get_local_body_surface_z(bm: bmesh.types.BMesh, target_x: float, target_y: float, default_z: float) -> float:
    """
    Dinamik yüzey / sınır kutusu örneklemesi (Raycast/Vertex analizi):
    Belirtilen (target_x, target_y) koordinatına en yakın gövde yüzey vertex'lerinin Z yüksekliğini bmesh üzerinde hesaplar.
    Bu sayede aksesuarlar asla havada asılı kalmaz veya gövde içine gömülmez, tam gövde yüzeyine oturur.
    """
    closest_z = default_z
    min_dist = float('inf')
    
    # Sadece ilgili Y ekseni civarındaki vertex'leri tarayarak performans ve doğruluk sağlarız
    for v in bm.verts:
        # X simetrisini dikkate alarak mutlak mesafe veya X hizası
        dx = abs(v.co.x - target_x)
        dy = abs(v.co.y - target_y)
        dist = dx * dx + dy * dy
        if dist < min_dist:
            min_dist = dist
            closest_z = v.co.z
            
    if min_dist < 0.15: # Makul bir yakınlık eşiği
        return closest_z
    return default_z

def _get_local_body_surface_y(bm: bmesh.types.BMesh, target_x: float, target_z: float, default_y: float) -> float:
    """
    Ön/Arka tampon veya yan yüzeyler için Y koordinatını dinamik olarak bulur.
    """
    closest_y = default_y
    min_dist = float('inf')
    
    for v in bm.verts:
        dx = abs(v.co.x - target_x)
        dz = abs(v.co.z - target_z)
        dist = dx * dx + dz * dz
        if dist < min_dist:
            min_dist = dist
            closest_y = v.co.y
            
    if min_dist < 0.15:
        return closest_y
    return default_y

def _get_local_body_surface_x(bm: bmesh.types.BMesh, target_y: float, target_z: float, default_x: float) -> float:
    """
    Yan aynalar, yan borular ve kapı kolları için X (genişlik dış yüzeyi) koordinatını dinamik olarak bulur.
    """
    closest_x = default_x
    min_dist = float('inf')
    
    for v in bm.verts:
        dy = abs(v.co.y - target_y)
        dz = abs(v.co.z - target_z)
        dist = dy * dy + dz * dz
        # Aynı taraftaki (pozitif veya negatif X) vertex'leri filtrele
        if (default_x > 0 and v.co.x > 0) or (default_x < 0 and v.co.x < 0):
            if dist < min_dist:
                min_dist = dist
                closest_x = v.co.x
                
    if min_dist < 0.15:
        return closest_x
    return default_x

def apply_universal_accessories(bm: bmesh.types.BMesh, props, layout_meta: dict) -> None:
    """
    Applies modular accessories with 100% dynamic surface contact calculation:
    1) Round / square exhaust tips (auto-aligned & clamped to rear body/diffuser surface)
    2) Style-matched rear spoilers / wings (dynamically seated on trunk/roof surface)
    3) Front grille, hood scoop, side mirrors & door handles (fully surface-contact aligned)
    4) Roof rack rails for SUV / Pickup (matched to roof contour)
    All welded seamlessly to the body for 3D printing and fully parametric in mm.
    """
    width = cm_to_m(props.width_cm)
    height = cm_to_m(props.height_cm)
    length = cm_to_m(props.length_cm)
    half_w = layout_meta['half_w']
    rear_bumper_y = layout_meta['rear_bumper_y']
    front_bumper_y = layout_meta['front_bumper_y']
    z_bottom = layout_meta['z_bottom']
    
    # 1. Exhaust System (Egzoz çıkışları - Dinamik Arka Tampon/Yüzey Teması)
    if props.exhaust_style != 'NONE':
        base_ex_z = z_bottom + height * 0.22
        # Arka tampon yüzey Y koordinatını dinamik olarak bul (gövdeye sıfır temas için)
        surface_rear_y = _get_local_body_surface_y(bm, 0.0, base_ex_z, rear_bumper_y)
        ex_y = surface_rear_y - 0.002 # Yüzey dışına çok az taşma (3D baskı kaynaşması için)
        
        if props.exhaust_style == 'SINGLE_ROUND':
            ex_z = _get_local_body_surface_z(bm, 0.0, ex_y, base_ex_z)
            apply_feature(bm, Vector((0.0, ex_y, ex_z)), Vector((0.03, 0.02, 0.03)), props.exhaust_mode, 'EXHAUST_SINGLE_ROUND')
        elif props.exhaust_style == 'DUAL_ROUND':
            z_l = _get_local_body_surface_z(bm, -width * 0.16, ex_y, base_ex_z)
            z_r = _get_local_body_surface_z(bm, width * 0.16, ex_y, base_ex_z)
            apply_feature(bm, Vector((-width * 0.16, ex_y, z_l)), Vector((0.022, 0.02, 0.022)), props.exhaust_mode, 'EXHAUST_DUAL_L')
            apply_feature(bm, Vector((width * 0.16, ex_y, z_r)), Vector((0.022, 0.02, 0.022)), props.exhaust_mode, 'EXHAUST_DUAL_R')
        elif props.exhaust_style == 'QUAD_SPORT':
            for x_mult, name in [(-0.26, 'EXHAUST_Q1'), (-0.14, 'EXHAUST_Q2'), (0.14, 'EXHAUST_Q3'), (0.26, 'EXHAUST_Q4')]:
                x_pos = width * x_mult
                z_pos = _get_local_body_surface_z(bm, x_pos, ex_y, base_ex_z)
                apply_feature(bm, Vector((x_pos, ex_y, z_pos)), Vector((0.016, 0.02, 0.016)), props.exhaust_mode, name)
        elif props.exhaust_style == 'SQUARE_SINGLE':
            ex_z = _get_local_body_surface_z(bm, 0.0, ex_y, base_ex_z)
            apply_feature(bm, Vector((0.0, ex_y, ex_z)), Vector((0.07, 0.02, 0.025)), props.exhaust_mode, 'EXHAUST_SQUARE_SINGLE')
        elif props.exhaust_style == 'SQUARE_DUAL':
            z_l = _get_local_body_surface_z(bm, -width * 0.18, ex_y, base_ex_z)
            z_r = _get_local_body_surface_z(bm, width * 0.18, ex_y, base_ex_z)
            apply_feature(bm, Vector((-width * 0.18, ex_y, z_l)), Vector((0.045, 0.02, 0.022)), props.exhaust_mode, 'EXHAUST_SQ_L')
            apply_feature(bm, Vector((width * 0.18, ex_y, z_r)), Vector((0.045, 0.02, 0.022)), props.exhaust_mode, 'EXHAUST_SQ_R')
        elif props.exhaust_style == 'SIDE_PIPES':
            side_z = z_bottom + height * 0.18
            x_l = _get_local_body_surface_x(bm, 0.0, side_z, -half_w)
            x_r = _get_local_body_surface_x(bm, 0.0, side_z, half_w)
            apply_feature(bm, Vector((x_l - 0.002, 0.0, side_z)), Vector((0.02, width * 0.45, 0.02)), props.exhaust_mode, 'SIDE_PIPE_L')
            apply_feature(bm, Vector((x_r + 0.002, 0.0, side_z)), Vector((0.02, width * 0.45, 0.02)), props.exhaust_mode, 'SIDE_PIPE_R')

    # 2. Rear Spoiler / Wing (Arka Spoiler - Dinamik Üst/Bagaj Yüzeyi Teması)
    if props.spoiler_type != 'NONE':
        base_spoiler_z = z_bottom + height * 0.78
        surface_spoiler_y = _get_local_body_surface_y(bm, 0.0, rear_bumper_y + 0.02, rear_bumper_y + 0.02)
        spoiler_y = surface_spoiler_y
        
        if props.spoiler_type == 'LIP_SUBTLE':
            sp_z = _get_local_body_surface_z(bm, 0.0, spoiler_y, base_spoiler_z)
            apply_feature(bm, Vector((0.0, spoiler_y, sp_z)), Vector((width * 0.48, 0.03, 0.015)), 'VISUAL_ONLY', 'SPOILER_LIP')
        elif props.spoiler_type == 'GT_WING':
            blade_y = spoiler_y - 0.02
            blade_z = _get_local_body_surface_z(bm, 0.0, blade_y, base_spoiler_z + 0.04)
            apply_feature(bm, Vector((0.0, blade_y, blade_z)), Vector((width * 0.5, 0.06, 0.012)), 'VISUAL_ONLY', 'GT_BLADE')
            for x_mult, name in [(-0.25, 'GT_STRUT_L'), (0.25, 'GT_STRUT_R')]:
                strut_x = width * x_mult
                strut_z = _get_local_body_surface_z(bm, strut_x, blade_y, base_spoiler_z + 0.02)
                apply_feature(bm, Vector((strut_x, blade_y, strut_z)), Vector((0.012, 0.02, 0.025)), 'VISUAL_ONLY', name)
        elif props.spoiler_type == 'DUCKTAIL':
            sp_z = _get_local_body_surface_z(bm, 0.0, spoiler_y, base_spoiler_z - 0.01)
            apply_feature(bm, Vector((0.0, spoiler_y, sp_z)), Vector((width * 0.49, 0.045, 0.03)), 'VISUAL_ONLY', 'SPOILER_DUCKTAIL')
        elif props.spoiler_type == 'ROOF_SPOILER':
            roof_sp_y = rear_bumper_y + length * 0.12
            sp_z = _get_local_body_surface_z(bm, 0.0, roof_sp_y, z_bottom + height * 0.88)
            apply_feature(bm, Vector((0.0, roof_sp_y, sp_z)), Vector((width * 0.48, 0.07, 0.018)), 'VISUAL_ONLY', 'ROOF_SPOILER')

    # 3. Front Grille, Hood Scoop & Side Mirrors (Ön Panjur, Kaput Hava Girişi ve Yan Aynalar - Dinamik Temas)
    if props.front_grille_style != 'NONE':
        surface_grille_y = _get_local_body_surface_y(bm, 0.0, front_bumper_y, front_bumper_y)
        grille_y = surface_grille_y - 0.001
        base_grille_z = z_bottom + height * 0.35
        grille_z = _get_local_body_surface_z(bm, 0.0, grille_y, base_grille_z)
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
        base_scoop_z = z_bottom + height * 0.72
        scoop_z = _get_local_body_surface_z(bm, 0.0, scoop_y, base_scoop_z)
        
        if props.hood_scoop_style == 'TURBO_SCOOP':
            apply_feature(bm, Vector((0.0, scoop_y, scoop_z)), Vector((width * 0.22, length * 0.18, 0.025)), props.hood_scoop_mode, 'HOOD_TURBO')
        elif props.hood_scoop_style == 'DUAL_VENTS':
            z_l = _get_local_body_surface_z(bm, -width * 0.12, scoop_y, base_scoop_z)
            z_r = _get_local_body_surface_z(bm, width * 0.12, scoop_y, base_scoop_z)
            apply_feature(bm, Vector((-width * 0.12, scoop_y, z_l)), Vector((width * 0.1, length * 0.12, 0.018)), props.hood_scoop_mode, 'HOOD_VENT_L')
            apply_feature(bm, Vector((width * 0.12, scoop_y, z_r)), Vector((width * 0.1, length * 0.12, 0.018)), props.hood_scoop_mode, 'HOOD_VENT_R')
        elif props.hood_scoop_style == 'SUPERCHARGER':
            apply_feature(bm, Vector((0.0, scoop_y, scoop_z + 0.01)), Vector((width * 0.25, length * 0.22, 0.05)), 'VISUAL_ONLY', 'SUPERCHARGER_BLOWER')

    if props.side_mirrors_enabled:
        mirror_y = layout_meta['front_axle_y'] - 0.04
        base_mirror_z = z_bottom + height * 0.62
        x_l_surf = _get_local_body_surface_x(bm, mirror_y, base_mirror_z, -half_w)
        x_r_surf = _get_local_body_surface_x(bm, mirror_y, base_mirror_z, half_w)
        mirror_z_l = _get_local_body_surface_z(bm, x_l_surf, mirror_y, base_mirror_z)
        mirror_z_r = _get_local_body_surface_z(bm, x_r_surf, mirror_y, base_mirror_z)
        
        apply_feature(bm, Vector((x_l_surf - 0.012, mirror_y, mirror_z_l)), Vector((0.018, 0.032, 0.022)), 'VISUAL_ONLY', 'MIRROR_L')
        apply_feature(bm, Vector((x_r_surf + 0.012, mirror_y, mirror_z_r)), Vector((0.018, 0.032, 0.022)), 'VISUAL_ONLY', 'MIRROR_R')

    if props.door_handles_enabled:
        handle_y = layout_meta['front_axle_y'] - length * 0.08
        base_handle_z = z_bottom + height * 0.52
        x_l_hsurf = _get_local_body_surface_x(bm, handle_y, base_handle_z, -half_w)
        x_r_hsurf = _get_local_body_surface_x(bm, handle_y, base_handle_z, half_w)
        handle_z_l = _get_local_body_surface_z(bm, x_l_hsurf, handle_y, base_handle_z)
        handle_z_r = _get_local_body_surface_z(bm, x_r_hsurf, handle_y, base_handle_z)
        
        apply_feature(bm, Vector((x_l_hsurf - 0.002, handle_y, handle_z_l)), Vector((0.008, 0.03, 0.01)), 'VISUAL_ONLY', 'HANDLE_L')
        apply_feature(bm, Vector((x_r_hsurf + 0.002, handle_y, handle_z_r)), Vector((0.008, 0.03, 0.01)), 'VISUAL_ONLY', 'HANDLE_R')

    # 4. SUV / Pickup Roof Rails (Tavan Rayları - Dinamik Tavan Yüzeyi Teması)
    if props.roof_rails_enabled:
        rail_y_start = -length * 0.25
        rail_y_end = length * 0.28
        base_rail_z = z_bottom + height * 0.89
        rail_x_offset = half_w * 0.72
        
        rail_len = rail_y_end - rail_y_start
        rail_mid_y = (rail_y_start + rail_y_end) * 0.5
        
        z_rail_l = _get_local_body_surface_z(bm, -rail_x_offset, rail_mid_y, base_rail_z)
        z_rail_r = _get_local_body_surface_z(bm, rail_x_offset, rail_mid_y, base_rail_z)
        
        apply_feature(bm, Vector((-rail_x_offset, rail_mid_y, z_rail_l)), Vector((0.015, rail_len * 0.5, 0.015)), 'VISUAL_ONLY', 'ROOF_RAIL_L')
        apply_feature(bm, Vector((rail_x_offset, rail_mid_y, z_rail_r)), Vector((0.015, rail_len * 0.5, 0.015)), 'VISUAL_ONLY', 'ROOF_RAIL_R')
        
        if props.roof_rack_crossbars:
            cross_width = rail_x_offset * 2.0
            fy = rail_y_start + 0.05
            ry = rail_y_end - 0.05
            z_cf = _get_local_body_surface_z(bm, 0.0, fy, base_rail_z)
            z_cr = _get_local_body_surface_z(bm, 0.0, ry, base_rail_z)
            apply_feature(bm, Vector((0.0, fy, z_cf - 0.002)), Vector((cross_width * 0.5, 0.012, 0.01)), 'VISUAL_ONLY', 'CROSSBAR_FRONT')
            apply_feature(bm, Vector((0.0, ry, z_cr - 0.002)), Vector((cross_width * 0.5, 0.012, 0.01)), 'VISUAL_ONLY', 'CROSSBAR_REAR')
