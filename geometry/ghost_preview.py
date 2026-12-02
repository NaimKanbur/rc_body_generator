import bpy
from ..utils.units import cm_to_m

def setup_ghost_guides(context, props) -> None:
    """
    Creates or updates the 'RC_Reference_Guides' collection containing ghost preview guides,
    reference wheels, and Arduino chassis bounding box.
    """
    if not props.ghost_preview_enabled:
        cleanup_ghost_guides()
        return
        
    guides_name = "RC_Reference_Guides"
    coll = bpy.data.collections.get(guides_name)
    if not coll:
        coll = bpy.data.collections.new(guides_name)
        context.scene.collection.children.link(coll)
        
    for obj in list(coll.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
        
    # 1. Arduino Chassis Box Guide
    if props.show_arduino_chassis_box:
        length = cm_to_m(props.length_cm) * 0.7
        width = cm_to_m(props.width_cm) * 0.75
        height = cm_to_m(props.height_cm) * 0.5
        
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, cm_to_m(props.ground_clearance_cm) + height * 0.5))
        box_obj = context.active_object
        box_obj.name = "Guide_Chassis_Box"
        box_obj.scale = (width, length, height)
        
        # Move to guides collection
        for c in box_obj.users_collection:
            c.objects.unlink(box_obj)
        coll.objects.link(box_obj)
        
        # Wireframe display
        box_obj.display_type = 'WIRE'

    # 2. Reference Wheels Guides
    if props.show_reference_wheels:
        wheel_dia = cm_to_m(props.wheel_diameter_cm)
        wheel_width = cm_to_m(props.wheel_width_cm)
        wheelbase = cm_to_m(props.wheelbase_cm)
        
        rear_y = -wheelbase * 0.5
        front_y = wheelbase * 0.5
        half_w = cm_to_m(props.width_cm) * 0.5 + 0.01
        z_wheel = cm_to_m(props.ground_clearance_cm) + wheel_dia * 0.5
        
        wheel_positions = [
            (-half_w, rear_y), (half_w, rear_y),
            (-half_w, front_y), (half_w, front_y)
        ]
        
        if props.wheel_count == '6':
            mid_y = (rear_y + front_y) * 0.5
            wheel_positions.extend([(-half_w, mid_y), (half_w, mid_y)])
            
        for i, (wx, wy) in enumerate(wheel_positions):
            bpy.ops.mesh.primitive_cylinder_add(radius=wheel_dia * 0.5, depth=wheel_width, location=(wx, wy, z_wheel))
            w_obj = context.active_object
            w_obj.name = f"Guide_Wheel_{i+1}"
            w_obj.rotation_euler.y = 1.57079 # Rotate cylinder upright
            
            for c in w_obj.users_collection:
                c.objects.unlink(w_obj)
            coll.objects.link(w_obj)
            w_obj.display_type = 'WIRE'

def cleanup_ghost_guides() -> None:
    """Removes reference guides collection if ghost preview is disabled."""
    coll = bpy.data.collections.get("RC_Reference_Guides")
    if coll:
        for obj in list(coll.objects):
            bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.collections.remove(coll)
