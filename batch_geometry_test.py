import sys
import os

# Attempt to import Blender Python API. If unavailable, skip the batch geometry test.
try:
    import bpy
    import bmesh
except ModuleNotFoundError:
    print("[RCBody] bpy (Blender Python) not available in this environment. Skipping batch geometry test.")
    sys.exit(0)

# Add current directory to sys.path for legacy compatibility (generally unnecessary for package imports).
sys.path.append(os.getcwd())

# Relative imports within the addon package – these modules rely on bpy, so they are only imported after the guard above.
from .geometry.base_chassis import generate_rc_body
from .geometry.validator import validate_body_geometry
from .geometry.print_prep import verify_accessory_contact
from .properties import RCBodyProperties

styles = ['BUGGY', 'DAILY', 'MUSCLE', 'OFFROAD', 'PICKUP', 'SPORTY', 'SUV', 'ULTRASPORT']

print("=== BATCH GEOMETRY VALIDATION TEST (6-8 STYLES) ===")
scene = bpy.context.scene

passed_count = 0
failed_count = 0

for style in styles:
    # Clear scene
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    
    props = scene.rc_body_props
    props.body_style = style
    props.chassis_preset = 'T3'
    props.enable_air_vent = True
    props.enable_bumper = True
    props.enable_rear_wing = True
    
    try:
        generate_rc_body(bpy.context, props)
        
        # Locate the main body object
        body_obj = None
        for obj in bpy.context.scene.objects:
            if obj.type == 'MESH' and ('Body' in obj.name or style.lower() in obj.name.lower()):
                body_obj = obj
                break
        if not body_obj and bpy.context.scene.objects:
            body_obj = bpy.context.scene.objects[0]
        
        if body_obj:
            val_res = validate_body_geometry(body_obj)
            status = val_res["status"]
            print(f"Style [{style}]: Object [{body_obj.name}] -> Status: {status}")
            for d in val_res["details"]:
                print(f"  - {d}")
            
            # --- BVH Accessory Contact Verification ---
            accessory_fail = False
            for obj in bpy.context.scene.objects:
                if obj.type == 'MESH' and obj != body_obj:
                    # Wheels are separate but not required to touch body; skip wheel objects
                    if obj.name.startswith('RC_Wheel_'):
                        continue
                    contact_ok = verify_accessory_contact(body_obj, obj, threshold=0.0001)
                    if not contact_ok:
                        accessory_fail = True
                        print(f"  - ACCESSORY CONTACT FAIL: {obj.name}")
            if accessory_fail:
                status = "FAIL"
                print(f"  - Overall Status: FAIL (accessory contact error)")
            
            if status == "PASS":
                passed_count += 1
            else:
                failed_count += 1
        else:
            print(f"Style [{style}]: FAIL - No mesh object generated.")
            failed_count += 1
    except Exception as e:
        print(f"Style [{style}]: EXCEPTION -> {str(e)}")
        failed_count += 1

print("\n========================================")
print(f"BATCH TEST SUMMARY: PASSED: {passed_count}, FAILED: {failed_count}")
print("========================================")
