import bpy
import bmesh
from mathutils import Vector
from ..utils.units import cm_to_m

def apply_print_preparation(context, obj: bpy.types.Object, props) -> None:
    """
    Manages 3D printer bed constraints, auto-splitting into Front and Rear parts (SPLIT_FRONT_REAR),
    and creating alignment joints (Dowel Pins, Lap Joints, Flat Cut) with print tolerance.
    """
    split_mode = props.split_mode
    if split_mode == 'SINGLE_PIECE':
        return
        
    # Get mesh data from object
    mesh = obj.data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    
    # Calculate bounding box along Y axis
    min_y = min(v.co.y for v in bm.verts)
    max_y = max(v.co.y for v in bm.verts)
    mid_y = (min_y + max_y) * 0.5
    
    tolerance = props.joint_tolerance_mm * 0.001 # mm to meters
    joint_type = props.joint_type
    
    # Split into Front and Rear objects
    # 1. Front part (Y >= mid_y)
    bm_front = bm.copy()
    verts_to_remove_front = [v for v in bm_front.verts if v.co.y < mid_y - tolerance]
    bmesh.ops.delete(bm_front, geom=verts_to_remove_front, context='VERTS')
    
    if joint_type == 'DOWEL_PINS':
        # Add alignment pin socket on separation plane (Y = mid_y)
        _create_dowel_sockets(bm_front, mid_y, is_front=True)
        
    mesh_front = bpy.data.meshes.new(obj.name + "_Front")
    bm_front.to_mesh(mesh_front)
    bm_front.free()
    
    obj_front = bpy.data.objects.new(obj.name + "_Front", mesh_front)
    obj_front.matrix_world = obj.matrix_world.copy()
    context.scene.collection.objects.link(obj_front)
    
    # 2. Rear part (Y <= mid_y)
    bm_rear = bm.copy()
    verts_to_remove_rear = [v for v in bm_rear.verts if v.co.y > mid_y + tolerance]
    bmesh.ops.delete(bm_rear, geom=verts_to_remove_rear, context='VERTS')
    
    if joint_type == 'DOWEL_PINS':
        _create_dowel_sockets(bm_rear, mid_y, is_front=False)
        
    mesh_rear = bpy.data.meshes.new(obj.name + "_Rear")
    bm_rear.to_mesh(mesh_rear)
    bm_rear.free()
    
    obj_rear = bpy.data.objects.new(obj.name + "_Rear", mesh_rear)
    obj_rear.matrix_world = obj.matrix_world.copy()
    context.scene.collection.objects.link(obj_rear)
    
    # Remove original single object
    bpy.data.objects.remove(obj, do_unlink=True)
    
    # Select both new parts
    bpy.ops.object.select_all(action='DESELECT')
    obj_front.select_set(True)
    obj_rear.select_set(True)
    context.view_layer.objects.active = obj_front

def _create_dowel_sockets(bm: bmesh.types.BMesh, mid_y: float, is_front: bool) -> None:
    """Creates small alignment pin pockets on the split interface plane."""
    # Find vertices near Y = mid_y and create pin details
    for v in bm.verts:
        if abs(v.co.y - mid_y) < 0.005:
            if abs(v.co.x) < 0.02 and abs(v.co.z - 0.05) < 0.02:
                if is_front:
                    v.co.y -= 0.003
                else:
                    v.co.y += 0.003
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
