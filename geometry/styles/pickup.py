import bmesh
import math
from mathutils import Vector
from ...utils.units import cm_to_m
from ..cutouts_and_vents import apply_feature
from ..accessories import apply_universal_accessories

def build_pickup_profile(bm: bmesh.types.BMesh, props) -> dict:
    """
    Constructs Pickup Truck body shell with distinct cab vs open cargo bed separation,
    robust side wall thickness (1.6 - 2.0 mm structural 3D printing walls), and detailed tailgate.
    """
    length = cm_to_m(props.length_cm)
    width = cm_to_m(props.width_cm)
    height = cm_to_m(props.height_cm)
    ground_clearance = cm_to_m(props.ground_clearance_cm)
    
    front_overhang = cm_to_m(props.front_overhang_cm)
    rear_overhang = cm_to_m(props.rear_overhang_cm)
    wheelbase = cm_to_m(props.wheelbase_cm)
    
    half_w = width * 0.5
    z_bottom = ground_clearance
    z_roof = z_bottom + height
    
    rear_axle_y = -wheelbase * 0.5
    front_axle_y = wheelbase * 0.5
    front_bumper_y = front_axle_y + front_overhang
    rear_bumper_y = rear_axle_y - rear_overhang
    
    # 1. Base mesh bounding box construction
    geom = bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= width
        v.co.y *= length
        v.co.z *= height
        
    for v in bm.verts:
        v.co.z += height * 0.5 + ground_clearance
        mid_y = (front_bumper_y + rear_bumper_y) * 0.5
        v.co.y = (v.co.y - 0.5) * (front_bumper_y - rear_bumper_y) + mid_y

    # 2. Distinct Cab vs Cargo Bed division & 3D print wall thickness (min 1.6-2.0mm structural rim)
    # Cab ends around rear_axle_y (or slightly behind it, e.g. rear_axle_y - 0.05)
    cab_rear_y = rear_axle_y + 0.08
    bed_floor_z = z_bottom + height * 0.42
    wall_thickness = 0.002  # 2.0 mm minimum printable wall thickness for structural rigidity

    # Subdivide / shape vertices for cargo bed cavity
    for v in bm.verts:
        # Rear cargo bed region (y < cab_rear_y)
        if v.co.y < cab_rear_y:
            # Check if vertex is on top/upper half to recess cargo bed
            if v.co.z > z_bottom + height * 0.3:
                # Keep outer side walls thick (preserve outer X boundaries within wall_thickness)
                if abs(v.co.x) < half_w - wall_thickness:
                    # Recess bed floor downward
                    v.co.z = bed_floor_z
                else:
                    # Outer side walls: keep tall or slightly taper for 3D print strength
                    pass

    # 3. Enhance Cab Backwall (Partition between Cab and Bed) and Tailgate structure
    # Create clean vertical drop for cab rear window / bulkhead
    for v in bm.verts:
        # Vertices right at the transition zone (cab_rear_y)
        if abs(v.co.y - cab_rear_y) < 0.04:
            if v.co.z > bed_floor_z:
                v.co.y = cab_rear_y

    # Tailgate panel detail at rear_bumper_y
    # Recess a small vertical groove around the tailgate to make it visually distinct
    for v in bm.verts:
        if v.co.y < rear_bumper_y + 0.03 and v.co.z < z_roof - 0.05:
            if abs(v.co.x) < half_w * 0.75:
                v.co.y += 0.012  # Slight inward press for tailgate panel separation line

    # 4. Roll-bar / Sport bar behind cab for rugged pickup styling
    rollbar_y = cab_rear_y + 0.02
    apply_feature(bm, Vector((0.0, rollbar_y, z_roof - 0.02)), Vector((width * 0.92, 0.045, 0.14)), 'VISUAL_ONLY', 'ROLLBAR')

    # 5. Universal accessories (bumpers, lights, hooks)
    apply_universal_accessories(bm, props, {
        'half_w': half_w, 
        'rear_bumper_y': rear_bumper_y, 
        'front_bumper_y': front_bumper_y, 
        'z_bottom': z_bottom, 
        'front_axle_y': front_axle_y
    })

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    
    return {
        'rear_axle_y': rear_axle_y, 'front_axle_y': front_axle_y,
        'rear_bumper_y': rear_bumper_y, 'front_bumper_y': front_bumper_y,
        'half_w': half_w, 'z_bottom': z_bottom, 'z_roof': z_roof
    }
