import bpy
from .geometry.base_chassis import generate_rc_body
from .geometry.print_prep import apply_print_preparation
from .geometry.ghost_preview import setup_ghost_guides

class RCBODY_OT_generate(bpy.types.Operator):
    bl_idname = "rcbody.generate"
    bl_label = "Gövdeyi Oluştur / Güncelle"
    bl_description = "Generates or updates the parametric RC car body shell based on current N-Panel parameters"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        props = context.scene.rc_body_props
        try:
            obj = generate_rc_body(context, props)
            if props.split_mode == 'SPLIT_FRONT_REAR':
                apply_print_preparation(context, obj, props)
            setup_ghost_guides(context, props)
            self.report({'INFO'}, "RC Body successfully generated & print prepared!")
        except Exception as e:
            self.report({'ERROR'}, f"Failed to generate RC Body: {str(e)}")
            import traceback
            traceback.print_exc()
            return {'CANCELLED'}
        return {'FINISHED'}

class RCBODY_OT_toggle_ghost_part(bpy.types.Operator):
    bl_idname = "rcbody.toggle_ghost_part"
    bl_label = "Toggle Ghost Part Activation"
    bl_description = "Activates or deactivates a selected accessory / ghost part in 3D view"
    bl_options = {'REGISTER', 'UNDO'}

    part_name: bpy.props.StringProperty(name="Part Name")

    def execute(self, context):
        self.report({'INFO'}, f"Toggled activation for ghost part: {self.part_name}")
        return {'FINISHED'}

class RCBODY_OT_cycle_part_variant(bpy.types.Operator):
    bl_idname = "rcbody.cycle_part_variant"
    bl_label = "Cycle Part Variant"
    bl_description = "Cycles through available design variants for the selected part"
    bl_options = {'REGISTER', 'UNDO'}

    property_name: bpy.props.StringProperty(name="Property Name")

    def execute(self, context):
        props = context.scene.rc_body_props
        if self.property_name == 'exhaust_style':
            current = props.exhaust_style
            styles = ['NONE', 'SINGLE_ROUND', 'DUAL_ROUND', 'QUAD_SPORT', 'SIDE_PIPES']
            next_idx = (styles.index(current) + 1) % len(styles)
            props.exhaust_style = styles[next_idx]
            self.report({'INFO'}, f"Exhaust Style cycled to: {props.exhaust_style}")
        elif self.property_name == 'body_style':
            current = props.body_style
            styles = ['SUV', 'OFFROAD', 'SPORTY', 'DAILY', 'ULTRA_SPORT', 'PICKUP', 'MUSCLE', 'BUGGY']
            next_idx = (styles.index(current) + 1) % len(styles)
            props.body_style = styles[next_idx]
            self.report({'INFO'}, f"Body Style cycled to: {props.body_style}")
        bpy.ops.rcbody.generate()
        return {'FINISHED'}

classes = [
    RCBODY_OT_generate,
    RCBODY_OT_toggle_ghost_part,
    RCBODY_OT_cycle_part_variant,
]

def register():
    for cls in classes:
        if hasattr(bpy.types, cls.__name__):
            bpy.utils.unregister_class(getattr(bpy.types, cls.__name__))
        bpy.utils.register_class(cls)

def unregister():
    for cls in reversed(classes):
        if hasattr(bpy.types, cls.__name__):
            bpy.utils.unregister_class(getattr(bpy.types, cls.__name__))
