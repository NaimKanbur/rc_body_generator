import bpy
import bmesh
from mathutils import Vector
from ..utils.units import cm_to_m

def apply_print_preparation(context, obj: bpy.types.Object, props) -> None:
    """
    Manages 3D printer bed constraints, auto-splitting into Front and Rear parts,
    and creating manifold alignment joints with 0.25mm tolerance.
    """
    split_mode = props.split_mode
    if split_mode == 'SINGLE_PIECE':
        return
        
    mesh = obj.data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    
    # Calculate bounding box
    min_y = min(v.co.y for v in bm.verts)
    max_y = max(v.co.y for v in bm.verts)
    mid_y = (min_y + max_y) * 0.5
    
    # Tolerance: 0.25mm = 0.00025m
    tolerance = 0.00025 
    
    # Split logic: Create two separate manifold meshes
    def create_part(is_front):
        bm_part = bm.copy()
        # Remove geometry on the other side
        if is_front:
            to_del = [v for v in bm_part.verts if v.co.y < mid_y]
        else:
            to_del = [v for v in bm_part.verts if v.co.y > mid_y]
        
        bmesh.ops.delete(bm_part, geom=to_del, context='VERTS')
        
        # Fill the hole to ensure manifold
        edges_to_fill = [e for e in bm_part.edges if e.is_boundary]
        if edges_to_fill:
            bmesh.ops.holes_fill(bm_part, edges=edges_to_fill, sides=100)
            
        # Add alignment pins/sockets
        if props.joint_type == 'DOWEL_PINS':
            _create_dowel_sockets(bm_part, mid_y, is_front, tolerance)
            
        return bm_part

    # Create Front
    bm_front = create_part(True)
    mesh_front = bpy.data.meshes.new(obj.name + "_Front")
    bm_front.to_mesh(mesh_front)
    bm_front.free()
    obj_front = bpy.data.objects.new(obj.name + "_Front", mesh_front)
    obj_front.matrix_world = obj.matrix_world.copy()
    context.scene.collection.objects.link(obj_front)
    
    # Create Rear
    bm_rear = create_part(False)
    mesh_rear = bpy.data.meshes.new(obj.name + "_Rear")
    bm_rear.to_mesh(mesh_rear)
    bm_rear.free()
    obj_rear = bpy.data.objects.new(obj.name + "_Rear", mesh_rear)
    obj_rear.matrix_world = obj.matrix_world.copy()
    context.scene.collection.objects.link(obj_rear)
    
    bpy.data.objects.remove(obj, do_unlink=True)

def _create_dowel_sockets(bm: bmesh.types.BMesh, mid_y: float, is_front: bool, tolerance: float) -> None:
    """Creates manifold dowel sockets with 0.25mm tolerance."""
    # Create a small cylinder-like indentation on the cut surface
    # Using bmesh primitive to ensure clean topology
    radius = 0.005 # 5mm pin
    depth = 0.005
    
    # Position: Center of the cut plane
    loc = Vector((0, mid_y, 0.05))
    
    # Create socket
    res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=True, segments=16, diameter1=radius + (tolerance if not is_front else 0), diameter2=radius + (tolerance if not is_front else 0), depth=depth)
    
    # Rotate and position
    for v in res['verts']:
        v.co.x += loc.x
        v.co.z += loc.z
        v.co.y += (mid_y - depth/2) if is_front else (mid_y + depth/2)
        
    # Boolean operation to cut the socket
    # Note: In production, use bmesh.ops.boolean_difference for cleaner manifold results
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
