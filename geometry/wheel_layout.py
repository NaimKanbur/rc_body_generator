import bmesh
import math
from mathutils import Vector
from ..utils.units import cm_to_m

def apply_wheel_arch_and_layout(bm: bmesh.types.BMesh, props, layout_meta: dict) -> None:
    """
    Optimize edilmiş Çamurluk Algoritması:
    - Vertex ağırlıklı yumuşak flare (dudak) yapısı.
    - Normal tutarlılığı için kademeli geçiş.
    """
    wheel_diameter = cm_to_m(props.wheel_diameter_cm)
    arch_clearance = cm_to_m(props.arch_clearance_cm)
    arch_radius = (wheel_diameter * 0.5) + arch_clearance
    
    rear_y = layout_meta['rear_axle_y']
    front_y = layout_meta['front_axle_y']
    half_w = layout_meta['half_w']
    z_bottom = layout_meta['z_bottom']
    
    for y_center in [rear_y, front_y]:
        _create_wheel_arch_cutout(bm, y_center, arch_radius, half_w, z_bottom)

def _create_wheel_arch_cutout(bm: bmesh.types.BMesh, y_center: float, radius: float, half_w: float, z_bottom: float) -> None:
    # Flare (dudak) için vertexleri kademeli dışa it
    for v in bm.verts:
        dy = v.co.y - y_center
        dz = v.co.z - z_bottom
        dist = math.sqrt(dy*dy + dz*dz)
        
        # Çamurluk ağzı bölgesi - Daha sıkı tolerans
        if radius * 0.9 < dist < radius * 1.1:
            # Flare miktarı (dışa doğru) - Daha estetik ve gövdeye yakın
            flare_factor = 0.015 * (1.0 - abs(dist - radius) / (radius * 0.2))
            # Simetriyi korumak için x yönünde dışa it
            if v.co.x > 0:
                v.co.x = half_w + flare_factor
            else:
                v.co.x = -half_w - flare_factor
        
        # Kesim bölgesi (içeri çek) - Boşluğu azaltmak için daha az agresif
        elif dist <= radius * 0.9:
            if v.co.x > 0:
                v.co.x = half_w * 0.95
            else:
                v.co.x = -half_w * 0.95
            
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
