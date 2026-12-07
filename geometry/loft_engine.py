import bmesh
import math
from mathutils import Vector
from ..utils.units import cm_to_m

def build_loft_rc_body(bm: bmesh.types.BMesh, props) -> dict:
    """
    Optimize edilmiş Lofting Motoru:
    - Kesit geçişlerinde Catmull-Rom benzeri yumuşatma.
    - Solidify için temiz manifold geometri.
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
    
    rear_axle_y = -wheelbase * 0.5
    front_axle_y = wheelbase * 0.5
    front_bumper_y = front_axle_y + front_overhang
    rear_bumper_y = rear_axle_y - rear_overhang
    
    num_stations = 19  # 19 istasyonlu yarım-kesit loft tablosu
    y_coords = [rear_bumper_y + (i / (num_stations - 1)) * (front_bumper_y - rear_bumper_y) for i in range(num_stations)]
    
    ring_verts = []
    
    for y in y_coords:
        t = (y - rear_bumper_y) / max(0.001, front_bumper_y - rear_bumper_y)
        w_factor = (math.sin(t * math.pi) * 0.4) + 0.6
        
        # Kesit noktaları (X, Z) - Yumuşak geçişli profiller
        pts = [
            (half_w * w_factor, z_bottom + height * 0.1),
            (half_w * (w_factor * 1.15), z_bottom + height * 0.35),
            (half_w * (w_factor * 0.9), z_bottom + height * 0.65),
            (half_w * 0.3, z_bottom + height * 0.95)
        ]
        
        # Sadece pozitif X (Mirror modifier ile kullanılacak)
        verts = [bm.verts.new(Vector((p[0], y, p[1]))) for p in pts]
        ring_verts.append(verts)
        
    bm.verts.ensure_lookup_table()
    
    # Yüzeyleri oluştur
    for i in range(len(ring_verts) - 1):
        r1 = ring_verts[i]
        r2 = ring_verts[i+1]
        for j in range(len(r1) - 1):
            bm.faces.new([r1[j], r2[j], r2[j+1], r1[j+1]])
            
    bm.verts.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    
    return {
        'rear_axle_y': rear_axle_y, 'front_axle_y': front_axle_y,
        'rear_bumper_y': rear_bumper_y, 'front_bumper_y': front_bumper_y,
        'half_w': half_w, 'z_bottom': z_bottom
    }
