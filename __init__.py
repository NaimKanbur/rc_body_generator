bl_info = {
    "name": "RC / Arduino Body Studio",
    "author": "Paprika / RC Dev",
    "version": (1, 1, 0),
    "blender": (4, 0, 0),
    "location": "View3D > Sidebar > RC Body Gen",
    "description": "Parametric RC car body studio with 3D print engineering & ghost preview",
    "warning": "",
    "doc_url": "",
    "category": "Add Mesh",
}

import bpy
from .properties import RCBodyProperties
from . import properties
from . import operators
from . import ui_panel
from .geometry import camera_focus

def register():
    properties.register()
    operators.register()
    ui_panel.register()
    camera_focus.register()
    bpy.types.Scene.rc_body_props = bpy.props.PointerProperty(type=RCBodyProperties)

def unregister():
    if hasattr(bpy.types.Scene, "rc_body_props"):
        del bpy.types.Scene.rc_body_props
    camera_focus.unregister()
    ui_panel.unregister()
    operators.unregister()
    properties.unregister()

if __name__ == "__main__":
    register()
