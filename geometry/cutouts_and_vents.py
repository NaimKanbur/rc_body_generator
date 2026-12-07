import bmesh
import math
from mathutils import Vector
from ..utils.units import cm_to_m

def apply_feature(bm: bmesh.types.BMesh, center_pos: Vector, size: Vector, mode: str, feature_type: str = 'VENT') -> None:
    """
    Applies a parametric feature (vent, headlight socket, grille, etc.) onto the bmesh body.
    - mode == 'CUTOUT': Creates a through-hole / cavity through the wall thickness.
    - mode == 'VISUAL_ONLY': Creates a surface indentation (recess) or embossed panel without piercing.
    """
    if mode == 'CUTOUT':
        _create_cutout(bm, center_pos, size, feature_type)
    elif mode == 'VISUAL_ONLY':
        _create_visual_recess(bm, center_pos, size, feature_type)
        
    validate_and_clean_geometry(bm)

def _create_cutout(bm: bmesh.types.BMesh, center_pos: Vector, size: Vector, feature_type: str) -> None:
    """Carves a through-hole or recessed pocket representing a cutout with sharper edges."""
    hx, hy, hz = size.x * 0.5, size.y * 0.5, size.z * 0.5
    
    # Artırılmış derinlik ve keskinlik faktörü - daha agresif keskinlik
    depth_factor = 5.0 
    
    for v in bm.verts:
        if (center_pos.x - hx <= v.co.x <= center_pos.x + hx and
            center_pos.y - hy <= v.co.y <= center_pos.y + hy and
            center_pos.z - hz <= v.co.z <= center_pos.z + hz):
            
            # Daha agresif ve keskin kenarlı hava kanalları
            if abs(center_pos.x) > 0.01:
                push_dir = -4.0 if v.co.x > 0 else 4.0
                v.co.x += push_dir * size.z * depth_factor
            elif center_pos.y > 0.2:
                v.co.y -= size.z * (depth_factor + 2.0)
            elif center_pos.y < -0.2:
                v.co.y += size.z * (depth_factor + 2.0)
            else:
                v.co.z -= size.z * depth_factor * 2.5

def _create_visual_recess(bm: bmesh.types.BMesh, center_pos: Vector, size: Vector, feature_type: str) -> None:
    """Creates a clean, sharp-edged surface indentation for aerodynamic lines."""
    hx, hy, hz = size.x * 0.5, size.y * 0.5, size.z * 0.5
    
    for v in bm.verts:
        if (center_pos.x - hx <= v.co.x <= center_pos.x + hx and
            center_pos.y - hy <= v.co.y <= center_pos.y + hy and
            center_pos.z - hz <= v.co.z <= center_pos.z + hz):
            
            # Aerodinamik yan hatlar için çok daha keskin geçişler
            if abs(center_pos.x) > 0.01:
                push_dir = -4.0 if v.co.x > 0 else 4.0
                v.co.x += push_dir * size.z * 1.5
            elif abs(center_pos.y) > 0.2:
                v.co.y -= 0.15 if center_pos.y > 0 else -0.15
            else:
                v.co.z -= 0.15

def validate_and_clean_geometry(bm: bmesh.types.BMesh) -> None:
    """
    Cleans up redundant geometry, removes loose elements,
    merges duplicate vertices, and recalculates face normals.
    """
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0001)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)


def apply_front_bumper_air_intakes(bm: bmesh.types.BMesh, props, layout_meta: dict) -> None:
    """
    Ön tampon hava girişlerini (Front Bumper Air Intakes) keskin ve estetik bir şekilde ekler.
    - DUAL_CIRCULAR: Simetrik çift yuvarlak hava kanalı
    - QUAD_SLOT: Dörtgen slotlu agresif hava girişi
    - HONEYCOMB_MESH: Petek mesh deseni
    - NACA_DUCT: NACA profilli düşük sürüklü hava girişi
    """
    if props.front_bumper_air_intake_style == 'NONE':
        return

    width = layout_meta['half_w'] * 2.0
    height = cm_to_m(props.height_cm)
    front_bumper_y = layout_meta['front_bumper_y']
    z_bottom = layout_meta['z_bottom']

    # Hava girişleri, ön bumper bölgesinde (front_bumper_y) gövdenin yan tarafında yer alır
    intake_z = z_bottom + height * 0.55
    intake_y = front_bumper_y

    style = props.front_bumper_air_intake_style
    mode = props.front_bumper_air_intake_mode
    size_cm = props.front_bumper_air_intake_size_cm
    size_m = cm_to_m(size_cm)

    if style == 'DUAL_CIRCULAR':
        for x_sign in (-1, 1):
            x_pos = x_sign * (width * 0.38)
            # Daha büyük ve derin yuvarlak girişler
            apply_feature(bm, Vector((x_pos, intake_y, intake_z)),
                          Vector((size_m * 0.7, size_m * 0.7, size_m * 1.2)), mode, 'BUMPER_AIR_INTAKE')

    elif style == 'QUAD_SLOT':
        slot_positions = [
            (width * -0.35, intake_y, intake_z),
            (width * -0.12, intake_y, intake_z),
            (width * 0.12, intake_y, intake_z),
            (width * 0.35, intake_y, intake_z)
        ]
        for pos in slot_positions:
            # Daha geniş ve derin slotlar
            apply_feature(bm, Vector(pos), Vector((size_m * 0.35, size_m * 0.12, size_m * 1.2)), mode, 'BUMPER_SLOT')

    elif style == 'HONEYCOMB_MESH':
        cell_size = size_m * 0.35
        rows_cols = 3
        start_x = -width * 0.35
        for row in range(rows_cols):
            for col in range(rows_cols):
                x_pos = start_x + col * cell_size * 1.2
                z_variation = (row - 1) * cell_size * 0.5
                # Daha belirgin petek hücreleri
                apply_feature(bm, Vector((x_pos, intake_y, intake_z + z_variation)),
                              Vector((cell_size * 1.0, cell_size * 1.0, cell_size * 1.5)), mode, 'BUMPER_HONEYCOMB')

    elif style == 'NACA_DUCT':
        naca_length = width * 0.7
        naca_width = size_m * 0.25
        naca_depth = size_m * 0.8
        center_x = 0.0
        # Daha uzun ve derin NACA kanalı
        apply_feature(bm, Vector((center_x - naca_length * 0.3, intake_y, intake_z)),
                      Vector((naca_length, naca_width, naca_depth)), mode, 'NACA_DUCT')


def apply_side_body_aero_lines(bm: bmesh.types.BMesh, props, layout_meta: dict) -> None:
    """
    Yan gövde aerodinamik hatlarını (Side Body Aero Lines) keskin ve estetik bir şekilde ekler.
    - SHARP_CHARACTER_LINE: Gövde boyunca keskin karakter hattı
    - DUAL_SIDE_SCOOPS: Ön ve arka karga çift scoop kanalları
    - AIR_CURTAIN_CHANNEL: Tekerlek önü hava pardi kanalı
    - SIDE_SKIRT_VENTS: Yan etek delikleri
    """
    if props.side_body_aero_line_style == 'NONE':
        return

    width = layout_meta['half_w'] * 2.0
    height = cm_to_m(props.height_cm)
    z_bottom = layout_meta['z_bottom']
    front_axle_y = layout_meta['front_axle_y']
    rear_axle_y = layout_meta['rear_axle_y']

    line_depth = cm_to_m(props.side_body_aero_line_depth_cm)
    style = props.side_body_aero_line_style

    if style == 'SHARP_CHARACTER_LINE':
        for x_sign in (-1, 1):
            x_pos = x_sign * layout_meta['half_w']
            # Daha keskin ve derin karakter hattı
            apply_feature(bm, Vector((x_pos, rear_axle_y + 0.02, z_bottom + height * 0.3)),
                          Vector((line_depth * 2.5, front_axle_y - rear_axle_y - 0.04, line_depth * 1.2)), 'VISUAL_ONLY', 'SHARP_CHARACTER_LINE')

    elif style == 'DUAL_SIDE_SCOOPS':
        scoop_z = z_bottom + height * 0.45
        # Ön ve arka scoop'ları daha geniş ve derin
        apply_feature(bm, Vector((-width * 0.4, front_axle_y - 0.02, scoop_z)),
                      Vector((width * 0.65, 0.08, scoop_z - z_bottom)), 'VISUAL_ONLY', 'SIDE_SCOOP_FRONT')
        apply_feature(bm, Vector((-width * 0.4, rear_axle_y + 0.02, scoop_z)),
                      Vector((width * 0.65, 0.08, scoop_z - z_bottom)), 'VISUAL_ONLY', 'SIDE_SCOOP_REAR')

    elif style == 'AIR_CURTAIN_CHANNEL':
        channel_z = z_bottom + height * 0.25
        for x_sign in (-1, 1):
            x_pos = x_sign * (layout_meta['half_w'] * 0.85)
            # Daha belirgin hava pardi kanalı
            apply_feature(bm, Vector((x_pos, rear_axle_y + 0.03, channel_z)),
                          Vector((line_depth * 2.0, front_axle_y - rear_axle_y - 0.06, line_depth * 1.0)), 'VISUAL_ONLY', 'AIR_CURTAIN_CHANNEL')

    elif style == 'SIDE_SKIRT_VENTS':
        vent_z = z_bottom + height * 0.35
        vent_spacing = cm_to_m(1.5)
        vent_count = int((front_axle_y - rear_axle_y) / vent_spacing)
        for i in range(vent_count):
            vent_y = rear_axle_y + (i + 1) * vent_spacing
            for x_sign in (-1, 1):
                x_pos = x_sign * (layout_meta['half_w'] * 0.9)
                # Daha büyük ve derin yan etek delikleri
                apply_feature(bm, Vector((x_pos, vent_y, vent_z)),
                              Vector((line_depth * 0.8, vent_spacing * 0.5, line_depth * 0.5)), 'CUTOUT', 'SIDE_SKIRT_VENT')
