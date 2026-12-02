import bpy
import mathutils
from .presets.t3_chassis_data import T3_VERTICES, T3_FACES

import bpy
import mathutils
from .presets.t3_chassis_data import T3_VERTICES, T3_FACES
from .geometry.camera_focus import update_camera_focus

class RCBODY_OT_import_t3_chassis(bpy.types.Operator):
    bl_idname = "rcbody.import_t3_chassis"
    bl_label = "T3-CarChasis (Hazır Arduino Şasi)"
    bl_description = "Imports the built-in T3 Arduino chassis reference mesh, centers at 0,0,0, aligns X/Y forward axis with body, updates props.length and width, and focuses camera on vehicle"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        try:
            obj_name = "T3_Chassis"
            existing = bpy.data.objects.get(obj_name)
            if existing:
                bpy.data.objects.remove(existing, do_unlink=True)

            mesh = bpy.data.meshes.new(obj_name)
            mesh.from_pydata(T3_VERTICES, [], T3_FACES)
            mesh.update()

            obj = bpy.data.objects.new(obj_name, mesh)
            context.collection.objects.link(obj)
            context.view_layer.objects.active = obj
            obj.select_set(True)

            props = getattr(context.scene, "rc_body_props", None)
            gc = props.ground_clearance_cm if props else 20.0

            context.view_layer.update()
            bbox = [mathutils.Vector(v) for v in obj.bound_box]
            min_v = mathutils.Vector((min(v.x for v in bbox), min(v.y for v in bbox), min(v.z for v in bbox)))
            max_v = mathutils.Vector((max(v.x for v in bbox), max(v.y for v in bbox), max(v.z for v in bbox)))
            dims = max_v - min_v
            max_dim = max(dims.x, dims.y, dims.z)

            # Scale down if in mm units (real milimeter scale to meters conversion factor 0.001)
            if max_dim > 10.0:
                obj.scale = (0.001, 0.001, 0.001)
                bpy.ops.object.transform_apply(scale=True)
                context.view_layer.update()
                bbox = [mathutils.Vector(v) for v in obj.bound_box]
                min_v = mathutils.Vector((min(v.x for v in bbox), min(v.y for v in bbox), min(v.z for v in bbox)))
                max_v = mathutils.Vector((max(v.x for v in bbox), max(v.y for v in bbox), max(v.z for v in bbox)))
                dims = max_v - min_v

            # Center origin at bounds center and snap to X=0, Y=0, Z=ground clearance (0.001 scale factor applied)
            bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
            obj.location = (0.0, 0.0, gc * 0.001)
            
            # Align long axis with vehicle forward axis (+Y)
            if dims.x > dims.y:
                obj.rotation_euler.z = 1.57079  # 90 degrees rotation to align X length with Y forward axis
                context.view_layer.update()
                bbox = [mathutils.Vector(v) for v in obj.bound_box]
                min_v = mathutils.Vector((min(v.x for v in bbox), min(v.y for v in bbox), min(v.z for v in bbox)))
                max_v = mathutils.Vector((max(v.x for v in bbox), max(v.y for v in bbox), max(v.z for v in bbox)))
                dims = max_v - min_v

            chassis_length_mm = round(dims.y * 1000.0, 1)
            chassis_width_mm = round(dims.x * 1000.0, 1)

            if props:
                props.length_cm = chassis_length_mm
                props.width_cm = chassis_width_mm
                props.wheelbase_cm = round(chassis_length_mm * 0.6, 1)

            # Focus camera on vehicle objects (approx 40-50 cm distance, filling ~70% of frame)
            update_camera_focus(context, 'TOP_ISO')
            self.report({'INFO'}, f"T3_Chassis imported ({chassis_length_mm}x{chassis_width_mm} mm), centered at 0,0,0 and aligned!")
        except Exception as e:
            self.report({'ERROR'}, f"Failed to import T3 Chassis: {str(e)}")
            import traceback
            traceback.print_exc()
        return {'FINISHED'}

class RCBODY_OT_import_custom_stl(bpy.types.Operator):
    bl_idname = "rcbody.import_custom_stl"
    bl_label = "Özel STL Gövde/Şasi Yükle"
    bl_description = "Select and import a custom STL chassis or body file into the scene"
    bl_options = {'REGISTER', 'UNDO'}

    filepath: bpy.props.StringProperty(subtype="FILE_PATH")

    def execute(self, context):
        if not self.filepath:
            self.report({'WARNING'}, "No file selected!")
            return {'CANCELLED'}
        try:
            bpy.ops.wm.stl_import(filepath=self.filepath)
            imported_objs = context.selected_objects
            if imported_objs:
                obj = imported_objs[0]
                obj.name = "Custom_Reference_Model"
                context.view_layer.objects.active = obj

                props = getattr(context.scene, "rc_body_props", None)
                gc = props.ground_clearance_cm if props else 20.0

                context.view_layer.update()
                bbox = [mathutils.Vector(v) for v in obj.bound_box]
                min_v = mathutils.Vector((min(v.x for v in bbox), min(v.y for v in bbox), min(v.z for v in bbox)))
                max_v = mathutils.Vector((max(v.x for v in bbox), max(v.y for v in bbox), max(v.z for v in bbox)))
                dims = max_v - min_v
                max_dim = max(dims.x, dims.y, dims.z)

                if max_dim > 10.0:
                    obj.scale = (0.001, 0.001, 0.001)
                    bpy.ops.object.transform_apply(scale=True)
                    context.view_layer.update()
                    bbox = [mathutils.Vector(v) for v in obj.bound_box]
                    min_v = mathutils.Vector((min(v.x for v in bbox), min(v.y for v in bbox), min(v.z for v in bbox)))
                    max_v = mathutils.Vector((max(v.x for v in bbox), max(v.y for v in bbox), max(v.z for v in bbox)))
                    dims = max_v - min_v

                bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
                obj.location.x = 0.0
                obj.location.y = 0.0
                obj.location.z = gc * 0.001

                chassis_length_mm = round(dims.y * 1000.0, 1)
                chassis_width_mm = round(dims.x * 1000.0, 1)

                if props:
                    props.length_cm = chassis_length_mm
                    props.width_cm = chassis_width_mm
                    props.wheelbase_cm = round(chassis_length_mm * 0.6, 1)

                update_camera_focus(context, 'TOP_ISO')
                self.report({'INFO'}, f"Successfully imported {obj.name} ({chassis_length_mm}x{chassis_width_mm} mm)")
        except Exception as e:
            self.report({'ERROR'}, f"STL Import Error: {str(e)}")
            import traceback
            traceback.print_exc()
        return {'FINISHED'}

    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}


import bpy
import traceback



class RCBODY_OT_export_stl(bpy.types.Operator):
    bl_idname = "rcbody.export_stl"
    bl_label = "STL Dışa Aktar"
    bl_description = "Exports selected RC body or parts to STL using Blender 5.1 native wm.stl_export operator"
    bl_options = {'REGISTER', 'UNDO'}

    filepath: bpy.props.StringProperty(subtype="FILE_PATH")
    export_selected_objects: bpy.props.BoolProperty(name="Export Selected", default=True)

    def execute(self, context):
        if not self.filepath:
            self.filepath = bpy.path.ensure_ext(bpy.data.filepath or "rc_body_export", ".stl")
        try:
            bpy.ops.wm.stl_export(
                filepath=self.filepath,
                export_selected_objects=self.export_selected_objects
            )
            self.report({'INFO'}, f"Successfully exported STL to {self.filepath}")
        except Exception as e:
            self.report({'ERROR'}, f"STL Export Error: {str(e)}")
            import traceback
            traceback.print_exc()
        return {'FINISHED'}

    def invoke(self, context, event):
        if not self.filepath:
            self.filepath = bpy.path.ensure_ext(bpy.data.filepath or "rc_body_export", ".stl")
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}

class VIEW3D_PT_rc_body_panel(bpy.types.Panel):
    bl_label = "RC Body Studio"
    bl_idname = "VIEW3D_PT_rc_body_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "RC Body Gen"

    def draw(self, context):
        layout = self.layout
        
        try:
            props = getattr(context.scene, "rc_body_props", None)
            if props is None:
                box = layout.box()
                box.label(text="Properties not initialized!", icon='ERROR')
                box.label(text="Please restart Blender or re-enable addon.")
                return

            row = layout.row(align=True)
            row.scale_y = 1.4
            row = layout.row(align=True)
            row.scale_y = 1.4
            row.operator("rcbody.run_batch_test", text="Otomatik Test Modu (Tüm Modeller)", icon='CHECKBOX_HLT')
            layout.separator()

            row.operator("rcbody.generate", icon='MOD_BUILD')
            layout.separator()
            layout.prop(props, "ui_tab", expand=True)
            layout.separator()

            tab = props.ui_tab
            if tab == 'DESIGN':
                layout.operator("rcbody.import_t3_chassis", icon='MESH_DATA')
                layout.operator("rcbody.import_custom_stl", icon='IMPORT')
                layout.separator()
                box = layout.box()
                box.label(text="Vehicle Style", icon='MESH_CUBE')
                box.prop(props, "body_style")
                box.operator("rcbody.cycle_part_variant", text="Cycle Style").property_name = 'body_style'

                box = layout.box()
                box.label(text="Dimensions (cm)", icon='DRIVER_TRANSFORM')
                box.prop(props, "length_cm")
                box.prop(props, "width_cm")
                box.prop(props, "height_cm")
                box.prop(props, "wall_thickness_cm")
                box.prop(props, "ground_clearance_cm")

                box = layout.box()
                box.label(text="Wheels & Axles", icon='MESH_CYLINDER')
                box.prop(props, "wheel_count")
                if props.wheel_count == '3': box.prop(props, "trike_layout")
                elif props.wheel_count == '2':
                    box.prop(props, "active_axle_2wheel")
                    box.prop(props, "unused_wheel_arch_mode")
                box.prop(props, "wheelbase_cm")
                box.prop(props, "front_overhang_cm")
                box.prop(props, "rear_overhang_cm")
                box.prop(props, "front_track_width_cm")
                box.prop(props, "rear_track_width_cm")
                box.prop(props, "wheel_diameter_cm")
                box.prop(props, "wheel_width_cm")

            elif tab == 'CUSTOMIZE':
                box = layout.box()
                box.label(text="Aksesuarlar ve Görünüm", icon='GHOST_DISABLED')
                box.prop(props, "ghost_preview_enabled")
                box.separator()
                box.label(text="1) Egzoz Çıkışları (Difüzör/Tampon)", icon='MODIFIER')
                box.prop(props, "exhaust_style")
                box.prop(props, "exhaust_mode")
                box.separator()
                box.label(text="2) Arka Spoiler / Kanat", icon='MODIFIER')
                box.prop(props, "spoiler_type")
                box.separator()
                box.label(text="3) Ön Panjur, Kaput & Aynalar", icon='MESH_CUBE')
                box.prop(props, "front_grille_style")
                box.prop(props, "front_grille_mode")
                box.prop(props, "hood_scoop_style")
                box.prop(props, "hood_scoop_mode")
                box.prop(props, "side_mirrors_enabled")
                box.prop(props, "door_handles_enabled")
                box.separator()
                box.label(text="4) SUV / Pickup Tavan Rayları", icon='MODIFIER')
                box.prop(props, "roof_rails_enabled")
                box.prop(props, "roof_rack_crossbars")

            elif tab == 'HARDWARE':
                box = layout.box()
                box.label(text="Sensors & Guides", icon='TOOL_SETTINGS')
                box.prop(props, "sensor_cutout_type")
                box.prop(props, "chassis_mount_type")
                box.prop(props, "show_reference_wheels")
                box.prop(props, "show_arduino_chassis_box")

            elif tab == 'PRINT_3D':
                box = layout.box()
                box.label(text="3D Print Engineering", icon='FILE_3D')
                box.prop(props, "printer_preset")
                box.prop(props, "bed_x_cm")
                box.prop(props, "bed_y_cm")
                box.prop(props, "bed_z_cm")
                box.prop(props, "split_mode")
                if props.split_mode == 'SPLIT_FRONT_REAR':
                    box.prop(props, "joint_type")
                    box.prop(props, "joint_tolerance_mm")
                box.separator()
                box.operator("rcbody.export_stl", icon='EXPORT')

        except Exception as e:
            err_box = layout.box()
            err_box.label(text="UI DRAW ERROR!", icon='ERROR')
            for line in str(e).splitlines():
                err_box.label(text=line)
            tb = traceback.format_exc()
            for line in tb.splitlines()[-4:]:
                err_box.label(text=line)

classes = [
    RCBODY_OT_import_t3_chassis,
    RCBODY_OT_import_custom_stl,
    RCBODY_OT_export_stl,
    VIEW3D_PT_rc_body_panel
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


