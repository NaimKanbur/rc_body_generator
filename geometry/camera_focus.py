import bpy

def update_camera_focus(context, focus_type):
    """
    GTA Mod Garage style automatic camera focus manager.
    Adjusts viewport region_3d view_location, view_rotation, and view_distance.
    Focuses strictly on vehicle geometric center based on length, width, height, and ground clearance.
    """
    props = getattr(context.scene, "rc_body_props", None)
    if not props:
        return

    auto_focus = getattr(props, "auto_camera_focus", True)
    if not auto_focus:
        return

    space = context.space_data
    if space and space.type == 'VIEW_3D':
        region_3d = space.region_3d
        if region_3d:
            length = props.length_cm * 0.001
            width = props.width_cm * 0.001
            height = props.height_cm * 0.001
            clearance = props.ground_clearance_cm * 0.001
            center_z = clearance + height * 0.5

            if focus_type == 'REAR':
                # Rear bumper center: (0, -length * 0.5, center_z)
                region_3d.view_location = (0.0, -length * 0.5, center_z)
                region_3d.view_distance = max(length, width) * 2.2
                region_3d.view_rotation = bpy.mathutils.Euler((1.1, 0.0, 3.14159), 'XYZ').to_quaternion()
            elif focus_type == 'FRONT':
                # Front bumper center: (0, +length * 0.5, center_z)
                region_3d.view_location = (0.0, length * 0.5, center_z)
                region_3d.view_distance = max(length, width) * 2.2
                region_3d.view_rotation = bpy.mathutils.Euler((1.1, 0.0, 0.0), 'XYZ').to_quaternion()
            elif focus_type == 'SIDE':
                # Side / wheelbase / track middle: (0, 0, center_z)
                region_3d.view_location = (0.0, 0.0, center_z)
                region_3d.view_distance = max(length, width) * 2.2
                region_3d.view_rotation = bpy.mathutils.Euler((1.57079, 0.0, 1.57079), 'XYZ').to_quaternion()
            else:
                # General / Default / Body Generate (Full Center): (0, 0, center_z)
                region_3d.view_location = (0.0, 0.0, center_z)
                region_3d.view_distance = max(length, width) * 2.2
                region_3d.view_rotation = bpy.mathutils.Euler((0.7854, 0.0, 0.7854), 'XYZ').to_quaternion()

def trigger_camera_rear(self, context):
    update_camera_focus(context, 'REAR')

def trigger_camera_front(self, context):
    update_camera_focus(context, 'FRONT')

def trigger_camera_side(self, context):
    update_camera_focus(context, 'SIDE')

def trigger_camera_top(self, context):
    update_camera_focus(context, 'TOP_ISO')

def register():
    pass

def unregister():
    pass
