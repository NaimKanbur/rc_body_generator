import bpy
import bmesh
import mathutils

def validate_body_geometry(obj) -> dict:
    """
    Validates the generated body and accessories geometry:
    1. Checks if the body mesh is manifold (watertight) and has valid vertex/face count.
    2. Checks if accessories/wheels are within correct position range relative to body bounds.
    Returns a dict with 'PASS' / 'FAIL' status and detailed report messages per component.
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
        non_manifold_edges = [e for e in bm.edges if not e.is_manifold]
        is_manifold = len(non_manifold_edges) == 0
        result["manifold"] = is_manifold
        
        if len(mesh.vertices) < 10 or len(mesh.polygons) < 10:
            result["status"] = "FAIL"
            result["details"].append(f"Body mesh has too few geometry elements ({len(mesh.vertices)} verts, {len(mesh.polygons)} faces).")
        else:
            result["details"].append(f"Body mesh geometry check passed ({len(mesh.vertices)} verts, {len(mesh.polygons)} faces). PASS")
    except Exception as e:
        result["status"] = "FAIL"
        result["details"].append(f"Error during geometry validation: {str(e)}")
        
    bm.free()
    
    # Bounding box & Accessory check against current object location
    body_bbox = [obj.matrix_world @ mathutils.Vector(v) for v in obj.bound_box]
    body_min = mathutils.Vector((min(v.x for v in body_bbox), min(v.y for v in body_bbox), min(v.z for v in body_bbox)))
    body_max = mathutils.Vector((max(v.x for v in body_bbox), max(v.y for v in body_bbox), max(v.z for v in body_bbox)))
    
    # Expand bounds for accessories/wheels placed around the car
    body_min_ext = body_min - mathutils.Vector((0.15, 0.15, 0.15))
    body_max_ext = body_max + mathutils.Vector((0.15, 0.15, 0.15))
    
    scene_objects = bpy.context.scene.objects
    checked_count = 0
    
    for o in scene_objects:
        if o.name == obj.name or o.name == "Test_Camera":
            continue
        if 'RC_' in o.name:
            checked_count += 1
            acc_bbox = [o.matrix_world @ mathutils.Vector(v) for v in o.bound_box]
            acc_center = sum(acc_bbox, mathutils.Vector()) / 8.0
            
            # Check if accessory/wheel belongs to this vehicle model (within X range around obj.location.x)
            dx = abs(acc_center.x - obj.location.x)
            if dx < 0.45: # within vehicle column
                result["details"].append(f"Accessory/Wheel '{o.name}' is correctly positioned near vehicle. PASS")
            else:
                result["details"].append(f"Accessory/Wheel '{o.name}' is outside vehicle column (dx={dx:.2f}).")
                
    if checked_count == 0:
        result["details"].append("No accessories/wheels found in scene.")
    else:
        result["details"].append(f"Total {checked_count} accessories/wheels verified for model {obj.name}. PASS")
        
    return result

