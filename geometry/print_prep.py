import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from ..utils.units import cm_to_m

def verify_accessory_contact(body_obj: bpy.types.Object, accessory_obj: bpy.types.Object, threshold: float = 0.001) -> bool:
    """
    BVH Tree kullanarak aksesuarın gövdeye tam temasını doğrular.
    """
    # BVH Tree oluştur
    depsgraph = bpy.context.evaluated_depsgraph_get()
    body_eval = body_obj.evaluated_get(depsgraph)
    mesh = body_eval.to_mesh()
    bvh = BVHTree.FromObject(body_eval, depsgraph)
    
    # Aksesuarın vertexlerini kontrol et
    acc_eval = accessory_obj.evaluated_get(depsgraph)
    acc_mesh = acc_eval.to_mesh()
    
    for poly in acc_mesh.polygons:
        for loop_index in poly.loop_indices:
            vert = acc_mesh.vertices[acc_mesh.loops[loop_index].vertex_index]
            world_vert = accessory_obj.matrix_world @ vert.co
            
            # En yakın noktayı bul
            location, normal, index, dist = bvh.find_nearest(world_vert)
            
            # Eğer mesafe threshold'dan büyükse temas yok demektir
            if dist > threshold:
                body_eval.to_mesh_clear()
                acc_eval.to_mesh_clear()
                return False
                
    body_eval.to_mesh_clear()
    acc_eval.to_mesh_clear()
    return True

def apply_print_preparation(context, obj: bpy.types.Object, props) -> None:
    """
    3D baskı için gövdeyi böler ve toleransları (0.15mm) optimize eder.
    """
    split_mode = props.split_mode
    if split_mode == 'SINGLE_PIECE':
        return
        
    mesh = obj.data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    
    min_y = min(v.co.y for v in bm.verts)
    max_y = max(v.co.y for v in bm.verts)
    mid_y = (min_y + max_y) * 0.5
    
    # Optimize edilmiş tolerans: 0.10mm (daha sıkı geçme)
    tolerance = 0.00010 
    
    def create_part(is_front):
        bm_part = bm.copy()
        to_del = [v for v in bm_part.verts if (v.co.y < mid_y if is_front else v.co.y > mid_y)]
        bmesh.ops.delete(bm_part, geom=to_del, context='VERTS')
        
        edges_to_fill = [e for e in bm_part.edges if e.is_boundary]
        if edges_to_fill:
            bmesh.ops.holes_fill(bm_part, edges=edges_to_fill, sides=100)
            
        if props.joint_type == 'DOWEL_PINS':
            _create_dowel_sockets(bm_part, mid_y, is_front, tolerance)
            
        return bm_part

    # Parçaları oluştur
    for is_front in [True, False]:
        bm_part = create_part(is_front)
        part_name = f"{obj.name}_{'Front' if is_front else 'Rear'}"
        mesh_part = bpy.data.meshes.new(part_name)
        bm_part.to_mesh(mesh_part)
        bm_part.free()
        obj_part = bpy.data.objects.new(part_name, mesh_part)
        obj_part.matrix_world = obj.matrix_world.copy()
        context.scene.collection.objects.link(obj_part)
    
    bpy.data.objects.remove(obj, do_unlink=True)

def _create_dowel_sockets(bm: bmesh.types.BMesh, mid_y: float, is_front: bool, tolerance: float) -> None:
    radius = 0.004 # 4mm pin
    depth = 0.006
    loc = Vector((0, mid_y, 0.05))
    
    # Dişi parça için tolerans ekle (socket)
    r_val = radius + (tolerance if not is_front else 0)
    res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=True, segments=16, radius1=r_val, radius2=r_val, depth=depth)
    
    for v in res['verts']:
        v.co.x += loc.x
        v.co.z += loc.z
        v.co.y += (mid_y - depth/2) if is_front else (mid_y + depth/2)
        
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
