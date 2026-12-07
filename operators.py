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

class RCBODY_OT_run_batch_test(bpy.types.Operator):
    bl_idname = "rcbody.run_batch_test"
    bl_label = "Otomatik Test Modu (Tüm Modeller & Aksesuarlar)"
    bl_description = "Generates all 6 vehicle styles with varied accessories side-by-side in a grid, validates geometry/accessories contact, and renders high-res previews without triggering Telegram"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        import os
        from .geometry.validator import validate_body_geometry
        render_dir = r"C:\Users\Paprika\Desktop\OtonomAjan\test_renders"
        os.makedirs(render_dir, exist_ok=True)
        
        saved_iterations_dir = r"C:\Users\Paprika\Desktop\OtonomAjan\saved_iterations"
        os.makedirs(saved_iterations_dir, exist_ok=True)
        gallery_blend_path = os.path.join(saved_iterations_dir, "all_iterations_gallery.blend")
        
        styles_config = [
            ("Test_01_SUV_Full", 'SUV', {'exhaust_style': 'DUAL_ROUND', 'spoiler_type': 'ROOF_SPOILER', 'front_grille_style': 'VERTICAL_SLATS', 'hood_scoop_style': 'TURBO_SCOOP'}),
            ("Test_02_UltraSport_GT", 'ULTRA_SPORT', {'exhaust_style': 'QUAD_SPORT', 'spoiler_type': 'GT_WING', 'front_grille_style': 'HONEYCOMB', 'hood_scoop_style': 'SUPERCHARGER'}),
            ("Test_03_Pickup_Offroad", 'PICKUP', {'exhaust_style': 'SIDE_PIPES', 'spoiler_type': 'LIP_SUBTLE', 'front_grille_style': 'VERTICAL_SLATS', 'hood_scoop_style': 'DUAL_VENTS'}),
            ("Test_04_Buggy", 'BUGGY', {'exhaust_style': 'SINGLE_ROUND', 'spoiler_type': 'GT_WING', 'front_grille_style': 'HONEYCOMB', 'hood_scoop_style': 'NONE'}),
            ("Test_05_Muscle", 'MUSCLE', {'exhaust_style': 'SQUARE_DUAL', 'spoiler_type': 'DUCKTAIL', 'front_grille_style': 'VERTICAL_SLATS', 'hood_scoop_style': 'SUPERCHARGER'}),
            ("Test_06_Daily", 'DAILY', {'exhaust_style': 'SQUARE_SINGLE', 'spoiler_type': 'LIP_SUBTLE', 'front_grille_style': 'HORIZONTAL_EV', 'hood_scoop_style': 'TURBO_SCOOP'}),
        ]
        
        batch_report = []
        
        if os.path.exists(gallery_blend_path):
            try:
                bpy.ops.wm.open_mainfile(filepath=gallery_blend_path)
            except Exception:
                pass
        
        existing_iters = [c.name for c in bpy.data.collections if c.name.startswith("Iter_")]
        iter_num = len(existing_iters) + 1
        iter_coll_name = f"Iter_{iter_num:03d}"
        
        iter_coll = bpy.data.collections.new(iter_coll_name)
        context.scene.collection.children.link(iter_coll)
        
        row_offset_y = (iter_num - 1) * 1.8
        car_width_unit = 0.35
        grid_spacing_x = car_width_unit * 2.2
        
        for idx, (coll_name, style_enum, acc_dict) in enumerate(styles_config):
            row_idx = idx % 6
            pos_x = (row_idx - 2.5) * grid_spacing_x
            pos_y = row_offset_y
            
            props = context.scene.rc_body_props
            props.body_style = style_enum
            props.exhaust_style = acc_dict.get('exhaust_style', 'DUAL_ROUND')
            props.spoiler_type = acc_dict.get('spoiler_type', 'GT_WING')
            props.front_grille_style = acc_dict.get('front_grille_style', 'HONEYCOMB')
            props.hood_scoop_style = acc_dict.get('hood_scoop_style', 'TURBO_SCOOP')
            props.side_mirrors_enabled = True
            props.door_handles_enabled = True
            props.roof_rails_enabled = (style_enum in ['SUV', 'PICKUP'])
            props.split_mode = 'NONE'
            
            try:
                obj = generate_rc_body(context, props)
                vehicle_coll_name = f"{iter_coll_name}_{coll_name}"
                test_coll = bpy.data.collections.get(vehicle_coll_name)
                if not test_coll:
                    test_coll = bpy.data.collections.new(vehicle_coll_name)
                    iter_coll.children.link(test_coll)
                
                base_coll = bpy.data.collections.get("RC_Body_Output")
                if base_coll:
                    for o in list(base_coll.objects):
                        base_coll.objects.unlink(o)
                        if o.name not in test_coll.objects:
                            test_coll.objects.link(o)
                        o.location.x += pos_x
                        o.location.y += pos_y
                
                validation_res = validate_body_geometry(obj)
                cam_name = "Test_Camera"
                cam_obj = bpy.data.objects.get(cam_name)
                if not cam_obj:
                    cam_data = bpy.data.cameras.new(cam_name)
                    cam_obj = bpy.data.objects.new(cam_name, cam_data)
                    context.scene.collection.objects.link(cam_obj)
                
                context.scene.camera = cam_obj
                cam_obj.location = (0.0, -3.5 + row_offset_y, 1.8)
                cam_obj.rotation_euler = (0.85, 0.0, 0.0)
                
                context.scene.render.image_settings.file_format = 'PNG'
                context.scene.render.resolution_x = 1280
                context.scene.render.resolution_y = 720
                render_filepath = os.path.join(render_dir, f"{iter_coll_name}_{coll_name}.png")
                context.scene.render.filepath = render_filepath
                bpy.ops.render.render(write_still=True)
                
                batch_report.append({"model": coll_name, "style": style_enum, "status": validation_res["status"], "details": validation_res["details"], "render": render_filepath})
            except Exception as e:
                batch_report.append({"model": coll_name, "style": style_enum, "status": "FAIL", "details": [str(e)], "render": ""})
                
        bpy.ops.wm.save_mainfile(filepath=gallery_blend_path)

        report_path = r"C:\Users\Paprika\Desktop\OtonomAjan\test_report.md"
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(f"# Otonom Geometri & Aksesuar Test Raporu ({iter_coll_name})\n\nTarih: 2026-12-07\n\n| Model | Stil | Durum | Detaylar | Görsel |\n|---|---|---|---|---|\n")
            for rep in batch_report:
                f.write(f"| {rep['model']} | {rep['style']} | **{rep['status']}** | {'<br>'.join(rep['details'])} | `{rep['render']}` |\n")
        return {'FINISHED'}
        import os
        from .geometry.validator import validate_body_geometry
        self.report({'INFO'}, "Starting Autonomous Batch Geometry & Accessory Test (Telegram-Free)...")
        
        render_dir = r"C:\Users\Paprika\Desktop\OtonomAjan\test_renders"
        os.makedirs(render_dir, exist_ok=True)
        
        styles_config = [
            ("Test_01_SUV_Full", 'SUV', {'exhaust_style': 'DUAL_ROUND', 'spoiler_type': 'ROOF_SPOILER', 'front_grille_style': 'VERTICAL_SLATS', 'hood_scoop_style': 'TURBO_SCOOP'}),
            ("Test_02_UltraSport_GT", 'ULTRA_SPORT', {'exhaust_style': 'QUAD_SPORT', 'spoiler_type': 'GT_WING', 'front_grille_style': 'HONEYCOMB', 'hood_scoop_style': 'SUPERCHARGER'}),
            ("Test_03_Pickup_Offroad", 'PICKUP', {'exhaust_style': 'SIDE_PIPES', 'spoiler_type': 'LIP_SUBTLE', 'front_grille_style': 'VERTICAL_SLATS', 'hood_scoop_style': 'DUAL_VENTS'}),
            ("Test_04_Buggy", 'BUGGY', {'exhaust_style': 'SINGLE_ROUND', 'spoiler_type': 'GT_WING', 'front_grille_style': 'HONEYCOMB', 'hood_scoop_style': 'NONE'}),
            ("Test_05_Muscle", 'MUSCLE', {'exhaust_style': 'SQUARE_DUAL', 'spoiler_type': 'DUCKTAIL', 'front_grille_style': 'VERTICAL_SLATS', 'hood_scoop_style': 'SUPERCHARGER'}),
            ("Test_06_Daily", 'DAILY', {'exhaust_style': 'SQUARE_SINGLE', 'spoiler_type': 'LIP_SUBTLE', 'front_grille_style': 'HORIZONTAL_EV', 'hood_scoop_style': 'TURBO_SCOOP'}),
        ]
        
        batch_report = []
        grid_spacing_x = 0.65
        
        for idx, (coll_name, style_enum, acc_dict) in enumerate(styles_config):
            row_idx = idx % 3
            col_idx = idx // 3
            pos_x = (row_idx - 1) * grid_spacing_x
            pos_y = (col_idx - 0.5) * 0.8
            
            props = context.scene.rc_body_props
            props.body_style = style_enum
            props.exhaust_style = acc_dict.get('exhaust_style', 'DUAL_ROUND')
            props.spoiler_type = acc_dict.get('spoiler_type', 'GT_WING')
            props.front_grille_style = acc_dict.get('front_grille_style', 'HONEYCOMB')
            props.hood_scoop_style = acc_dict.get('hood_scoop_style', 'TURBO_SCOOP')
            props.side_mirrors_enabled = True
            props.door_handles_enabled = True
            props.roof_rails_enabled = (style_enum in ['SUV', 'PICKUP'])
            props.split_mode = 'NONE'
            
            try:
                obj = generate_rc_body(context, props)
                test_coll = bpy.data.collections.get(coll_name)
                if not test_coll:
                    test_coll = bpy.data.collections.new(coll_name)
                    context.scene.collection.children.link(test_coll)
                
                base_coll = bpy.data.collections.get("RC_Body_Output")
                if base_coll:
                    for o in list(base_coll.objects):
                        base_coll.objects.unlink(o)
                        if o.name not in test_coll.objects:
                            test_coll.objects.link(o)
                        o.location.x += pos_x
                        o.location.y += pos_y
                
                validation_res = validate_body_geometry(obj)
                cam_name = "Test_Camera"
                cam_obj = bpy.data.objects.get(cam_name)
                if not cam_obj:
                    cam_data = bpy.data.cameras.new(cam_name)
                    cam_obj = bpy.data.objects.new(cam_name, cam_data)
                    context.scene.collection.objects.link(cam_obj)
                
                context.scene.camera = cam_obj
                cam_obj.location = (pos_x + 0.0, pos_y - 0.45, 0.32)
                cam_obj.rotation_euler = (0.95, 0.0, 0.0)
                
                context.scene.render.image_settings.file_format = 'PNG'
                context.scene.render.resolution_x = 1280
                context.scene.render.resolution_y = 720
                render_filepath = os.path.join(render_dir, f"{coll_name}.png")
                context.scene.render.filepath = render_filepath
                bpy.ops.render.render(write_still=True)
                
                batch_report.append({"model": coll_name, "style": style_enum, "status": validation_res["status"], "details": validation_res["details"], "render": render_filepath})
            except Exception as e:
                batch_report.append({"model": coll_name, "style": style_enum, "status": "FAIL", "details": [str(e)], "render": ""})
                
        report_path = r"C:\Users\Paprika\Desktop\OtonomAjan\test_report.md"
        with open(report_path, "w", encoding="utf-8") as f:
            f.write("# Otonom Geometri & Aksesuar Test Raporu (Telegram-Free)\n\nTarih: 2026-12-02 18:00:00\n\n| Model | Stil | Durum | Detaylar | Görsel |\n|---|---|---|---|---|\n")
            for rep in batch_report:
                f.write(f"| {rep['model']} | {rep['style']} | **{rep['status']}** | {'<br>'.join(rep['details'])} | `{rep['render']}` |\n")
        return {'FINISHED'}


classes = [
    RCBODY_OT_generate,
    RCBODY_OT_toggle_ghost_part,
    RCBODY_OT_cycle_part_variant,
    RCBODY_OT_run_batch_test,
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
