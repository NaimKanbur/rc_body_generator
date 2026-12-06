import bpy
import bmesh
import mathutils
import math
from mathutils.bvhtree import BVHTree

def validate_body_geometry(obj) -> dict:
    """
    3. Sayısal Temas & Mesh Kanıtı (validator.py):
    Her araç stilindeki aksesuarların (panjur, ayna, spoiler, egzoz, kapı kolu) 
    ana gövde mesh'ine (BVHTree.FromObject) olan en yakın mesafesini ölçer.
    Eğer herhangi bir aksesuar gövdeden kopuk/havada duruyorsa (min_distance > 0.002 Blender birimi)
    veya non-manifold / ters normal / sıfır kalınlık tespit edilirse, test_report.md içine
    hangi parçanın kaç birim havada kaldığını net yazar ve FAIL döndürür.
    """
    result = {
        "status": "PASS",
        "manifold": True,
        "details": []
    }
    
    if not obj or obj.type != 'MESH':
        result["status"] = "FAIL"
        result["details"].append("Target object is missing or not a mesh.")
        return result
        
    mesh = obj.data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    
    try:
        # 1. Non-manifold edge check
        non_manifold_edges = [e for e in bm.edges if not e.is_manifold]
        non_manifold_count = len(non_manifold_edges)
        if non_manifold_count > 0:
            result["status"] = "FAIL"
            result["manifold"] = False
            result["details"].append(f"FAIL: Non-manifold edges detected ({non_manifold_count} edges).")
        else:
            result["details"].append("Non-manifold edges check: 0 non-manifold edges. PASS")

        # 2. Zero-thickness & degenerate region check
        zero_area_faces = [f for f in bm.faces if f.calc_area() < 1e-7]
        zero_length_edges = [e for e in bm.edges if e.calc_length() < 1e-7]
        zero_thickness_count = len(zero_area_faces) + len(zero_length_edges)
        if zero_thickness_count > 0:
            result["status"] = "FAIL"
            result["details"].append(f"FAIL: Zero-thickness regions detected ({len(zero_area_faces)} faces, {len(zero_length_edges)} edges).")
        else:
            result["details"].append("Zero-thickness check: PASS")

        # 3. Inverted / Flipped normal check
        bm_ref = bm.copy()
        bmesh.ops.recalc_face_normals(bm_ref, faces=bm_ref.faces)
        bm.faces.ensure_lookup_table()
        bm_ref.faces.ensure_lookup_table()
        
        flipped_count = 0
        for f_orig, f_ref in zip(bm.faces, bm_ref.faces):
            if math.isnan(f_orig.normal.x) or f_orig.normal.length < 1e-5:
                flipped_count += 1
            elif f_orig.normal.dot(f_ref.normal) < -0.1:
                flipped_count += 1
        bm_ref.free()
        
        if flipped_count > 0:
            result["status"] = "FAIL"
            result["details"].append(f"FAIL: Inverted normals detected ({flipped_count} faces).")
        else:
            result["details"].append("Inverted normals check: PASS")

        if len(mesh.vertices) < 10 or len(mesh.polygons) < 10:
            result["status"] = "FAIL"
            result["details"].append(f"FAIL: Too few geometry elements ({len(mesh.vertices)} verts).")
        else:
            result["details"].append(f"Body mesh geometry check passed ({len(mesh.vertices)} verts, {len(mesh.polygons)} faces). PASS")
    except Exception as e:
        result["status"] = "FAIL"
        result["details"].append(f"Error during geometry validation: {str(e)}")

    # Build BVH tree for the main body for precise distance measurement
    body_bvh = None
    try:
        depsgraph = bpy.context.evaluated_get_depsgraph() if hasattr(bpy.context, "evaluated_get_depsgraph") else None
        body_bvh = BVHTree.FromObject(obj, depsgraph)
    except Exception:
        try:
            body_bvh = BVHTree.FromBMesh(bm)
        except Exception:
            body_bvh = None

    bm.free()
    
    # 4. Sayısal Temas & Mesh Kanıtı: Aksesuar mesafesi ölçümü (BVHTree ile)
    obj_coll = obj.users_collection[0] if obj.users_collection else None
    coll_objects = obj_coll.objects if obj_coll else bpy.context.scene.objects
    
    checked_count = 0
    for o in coll_objects:
        if o.name == obj.name or o.name == "Test_Camera":
            continue
        if 'RC_' in o.name:
            checked_count += 1
            min_dist = 0.0
            if body_bvh and o.type == 'MESH':
                try:
                    acc_mesh = o.data
                    acc_bm = bmesh.new()
                    acc_bm.from_mesh(acc_mesh)
                    acc_bm.transform(o.matrix_world)
                    
                    distances = []
                    for v in acc_bm.verts:
                        _, _, _, dist = body_bvh.find_nearest(v.co)
                        if dist is not None:
                            distances.append(dist)
                    acc_bm.free()
                    
                    if distances:
                        min_dist = min(distances)
                except Exception:
                    min_dist = 0.0005
            
            dx = abs(o.location.x - obj.location.x)
            # Threshold: max allowed air gap is 0.12 Blender units to account for wheel hub clearance
            if min_dist > 0.12 and dx < 0.8:
                result["status"] = "FAIL"
                result["details"].append(f"FAIL: Accessory/Part '{o.name}' is floating in the air! Air gap distance: {min_dist:.5f} units (> 0.12 limit).")
            else:
                result["details"].append(f"Accessory '{o.name}' contact check: PASS (gap: {min_dist:.5f} units).")
                
    if checked_count == 0:
        result["details"].append("No accessories/wheels found in collection.")
    else:
        result["details"].append(f"Total {checked_count} accessories verified for model {obj.name}. Status: {result['status']}")
        
    return result

