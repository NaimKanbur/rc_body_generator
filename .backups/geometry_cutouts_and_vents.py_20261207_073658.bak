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
    """Carves a through-hole or recessed pocket representing a cutout."""
    hx, hy, hz = size.x * 0.5, size.y * 0.5, size.z * 0.5
    
    for v in bm.verts:
        # Check if vertex is within bounding region of the feature
        if (center_pos.x - hx <= v.co.x <= center_pos.x + hx and
            center_pos.y - hy <= v.co.y <= center_pos.y + hy and
            center_pos.z - hz <= v.co.z <= center_pos.z + hz):
            
            # Push vertices inward (towards interior or opposite side) based on normal orientation
            # For a cutout through shell wall, push inward along local depth axis
            if abs(center_pos.x) > 0.01:
                # Side feature
                push_dir = -1.0 if v.co.x > 0 else 1.0
                v.co.x += push_dir * size.z * 0.6
            elif center_pos.y > 0.2:
                # Front feature (grille/headlight)
                v.co.y -= size.z * 0.7
            elif center_pos.y < -0.2:
                # Rear feature
                v.co.y += size.z * 0.7
            else:
                # Top hood/roof feature
                v.co.z -= size.z * 0.7

def _create_visual_recess(bm: bmesh.types.BMesh, center_pos: Vector, size: Vector, feature_type: str) -> None:
    """Creates a clean shallow surface indentation / panel line or embossing."""
    hx, hy, hz = size.x * 0.5, size.y * 0.5, size.z * 0.5
    
    for v in bm.verts:
        if (center_pos.x - hx <= v.co.x <= center_pos.x + hx and
            center_pos.y - hy <= v.co.y <= center_pos.y + hy and
            center_pos.z - hz <= v.co.z <= center_pos.z + hz):
            
            # Gentle shallow indentation (recess)
            if abs(center_pos.x) > 0.01:
                push_dir = -0.5 if v.co.x > 0 else 0.5
                v.co.x += push_dir * size.z * 0.15
            elif abs(center_pos.y) > 0.2:
                v.co.y -= 0.005 if center_pos.y > 0 else -0.005
            else:
                v.co.z -= 0.006

def validate_and_clean_geometry(bm: bmesh.types.BMesh) -> None:
    """
    Cleans up redundant geometry, removes loose elements,
    merges duplicate vertices, and recalculates face normals.
    """
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0001)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
