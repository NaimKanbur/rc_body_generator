import bmesh
import math
from mathutils import Vector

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
    
    # Artırılmış derinlik ve keskinlik faktörü
    depth_factor = 2.2 
    
    for v in bm.verts:
        if (center_pos.x - hx <= v.co.x <= center_pos.x + hx and
            center_pos.y - hy <= v.co.y <= center_pos.y + hy and
            center_pos.z - hz <= v.co.z <= center_pos.z + hz):
            
            # Daha agresif ve keskin kenarlı hava kanalları
            if abs(center_pos.x) > 0.01:
                push_dir = -2.0 if v.co.x > 0 else 2.0
                v.co.x += push_dir * size.z * depth_factor
            elif center_pos.y > 0.2:
                v.co.y -= size.z * (depth_factor + 0.8)
            elif center_pos.y < -0.2:
                v.co.y += size.z * (depth_factor + 0.8)
            else:
                v.co.z -= size.z * depth_factor * 1.2

def _create_visual_recess(bm: bmesh.types.BMesh, center_pos: Vector, size: Vector, feature_type: str) -> None:
    """Creates a clean, sharp-edged surface indentation for aerodynamic lines."""
    hx, hy, hz = size.x * 0.5, size.y * 0.5, size.z * 0.5
    
    for v in bm.verts:
        if (center_pos.x - hx <= v.co.x <= center_pos.x + hx and
            center_pos.y - hy <= v.co.y <= center_pos.y + hy and
            center_pos.z - hz <= v.co.z <= center_pos.z + hz):
            
            # Aerodinamik yan hatlar için daha keskin geçişler
            if abs(center_pos.x) > 0.01:
                push_dir = -1.8 if v.co.x > 0 else 1.8
                v.co.x += push_dir * size.z * 0.6
            elif abs(center_pos.y) > 0.2:
                v.co.y -= 0.04 if center_pos.y > 0 else -0.04
            else:
                v.co.z -= 0.045

def validate_and_clean_geometry(bm: bmesh.types.BMesh) -> None:
    """
    Cleans up redundant geometry, removes loose elements,
    merges duplicate vertices, and recalculates face normals.
    """
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0001)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
