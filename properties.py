import bpy
from .properties_base import (
    SUVProperties,
    OffroadProperties,
    SportyProperties,
    DailyProperties,
    UltraSportProperties,
)

class RCBodyProperties(
    SUVProperties,
    OffroadProperties,
    SportyProperties,
    DailyProperties,
    UltraSportProperties,
):
    pass

classes = (
    SUVProperties,
    OffroadProperties,
    SportyProperties,
    DailyProperties,
    UltraSportProperties,
    RCBodyProperties,
)

def register():
    for cls in classes:
        try:
            if hasattr(bpy.types, cls.__name__):
                bpy.utils.unregister_class(getattr(bpy.types, cls.__name__))
        except Exception:
            pass
        try:
            bpy.utils.register_class(cls)
        except Exception as e:
            print(f"Skipping class {cls.__name__}: {e}")

def unregister():
    for cls in reversed(classes):
        try:
            if hasattr(bpy.types, cls.__name__):
                bpy.utils.unregister_class(getattr(bpy.types, cls.__name__))
        except Exception:
            pass


