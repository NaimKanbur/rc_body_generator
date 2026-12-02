import bpy

def cm_to_m(cm_value: float) -> float:
    """Converts millimeters/centimeters to meters for Blender internal units (using 1 mm = 0.001 m)."""
    return float(cm_value) * 0.001

def m_to_cm(m_value: float) -> float:
    """Converts meters to millimeters for UI display."""
    return float(m_value) * 1000.0

def validate_dimensions(props) -> None:
    """Validates and clamps property dimensions to safe physical ranges (in mm)."""
    if props.length_cm < 100.0:
        props.length_cm = 100.0
    elif props.length_cm > 1000.0:
        props.length_cm = 1000.0

    if props.width_cm < 50.0:
        props.width_cm = 50.0
    elif props.width_cm > 500.0:
        props.width_cm = 500.0

    if props.height_cm < 30.0:
        props.height_cm = 30.0
    elif props.height_cm > 400.0:
        props.height_cm = 400.0

    if props.wall_thickness_cm < 0.8:
        props.wall_thickness_cm = 0.8
    elif props.wall_thickness_cm > 10.0:
        props.wall_thickness_cm = 10.0

    if props.ground_clearance_cm < 0.0:
        props.ground_clearance_cm = 0.0
    elif props.ground_clearance_cm > 150.0:
        props.ground_clearance_cm = 150.0

    if props.wheel_diameter_cm < 20.0:
        props.wheel_diameter_cm = 20.0
    elif props.wheel_diameter_cm > 150.0:
        props.wheel_diameter_cm = 150.0

    if props.wheel_width_cm < 5.0:
        props.wheel_width_cm = 5.0
    elif props.wheel_width_cm > 60.0:
        props.wheel_width_cm = 60.0

    if props.arch_clearance_cm < 1.0:
        props.arch_clearance_cm = 1.0
    elif props.arch_clearance_cm > 20.0:
        props.arch_clearance_cm = 20.0

    if props.wheelbase_cm < 50.0:
        props.wheelbase_cm = 50.0
    elif props.wheelbase_cm > 800.0:
        props.wheelbase_cm = 800.0

    if props.front_overhang_cm < 10.0:
        props.front_overhang_cm = 10.0
    elif props.front_overhang_cm > 250.0:
        props.front_overhang_cm = 250.0

    if props.rear_overhang_cm < 10.0:
        props.rear_overhang_cm = 10.0
    elif props.rear_overhang_cm > 250.0:
        props.rear_overhang_cm = 250.0

