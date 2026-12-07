import bpy
from rc_body_generator.geometry.camera_focus import (
    trigger_camera_rear,
    trigger_camera_front,
    trigger_camera_side,
    trigger_camera_top,
)


def validate_dimensions(self):
    pass

class SUVProperties(bpy.types.PropertyGroup):
    suv_hood_style: bpy.props.EnumProperty(name="Hood", items=[('FLAT', "Flat", "Flat"), ('POWER_DOME', "Dome", "Dome"), ('VENTED', "Vented", "Vented")], default='POWER_DOME')
    suv_hood_vent_mode: bpy.props.EnumProperty(name="Hood Vent Mode", items=[('CUTOUT', "Cutout", "Cut"), ('VISUAL_ONLY', "Visual", "Visual")], default='VISUAL_ONLY')
    suv_grille_enabled: bpy.props.BoolProperty(name="Grille", default=True)
    suv_grille_style: bpy.props.EnumProperty(name="Grille Style", items=[('SLATS_VERTICAL', "Slats", "Slats"), ('HONEYCOMB', "Hex", "Hex"), ('MINIMAL_EV', "EV", "EV")], default='HONEYCOMB')
    suv_grille_mode: bpy.props.EnumProperty(name="Grille Mode", items=[('CUTOUT', "Cutout", "Cut"), ('VISUAL_ONLY', "Visual", "Visual")], default='VISUAL_ONLY')
    suv_headlight_style: bpy.props.EnumProperty(name="Headlight", items=[('SLIM_LED', "LED", "LED"), ('BOXY_CLASSIC', "Box", "Box")], default='SLIM_LED')
    suv_headlight_mode: bpy.props.EnumProperty(name="Headlight Mode", items=[('CUTOUT', "Cutout", "Cut"), ('VISUAL_ONLY', "Visual", "Visual")], default='CUTOUT')
    suv_led_bar_enabled: bpy.props.BoolProperty(name="LED Bar", default=True)
    suv_bumper_vents_enabled: bpy.props.BoolProperty(name="Bumper Vents", default=True)
    suv_bumper_vent_mode: bpy.props.EnumProperty(name="Bumper Vent Mode", items=[('CUTOUT', "Cutout", "Cut"), ('VISUAL_ONLY', "Visual", "Visual")], default='VISUAL_ONLY')
    suv_roof_rails_enabled: bpy.props.BoolProperty(name="Roof Rails", default=True)
    suv_roof_spoiler_enabled: bpy.props.BoolProperty(name="Spoiler", default=True)

class OffroadProperties(bpy.types.PropertyGroup):
    offroad_fender_flare_width_cm: bpy.props.FloatProperty(name="Fender Flare", default=0.8, min=0.1, max=3.0)
    offroad_snorkel_enabled: bpy.props.BoolProperty(name="Snorkel", default=True)
    offroad_snorkel_side: bpy.props.EnumProperty(name="Snorkel Side", items=[('LEFT', "Left", "Left"), ('RIGHT', "Right", "Right")], default='RIGHT')
    offroad_winch_bumper_enabled: bpy.props.BoolProperty(name="Winch Bumper", default=True)
    offroad_winch_mode: bpy.props.EnumProperty(name="Winch Mode", items=[('CUTOUT', "Cutout", "Cut"), ('VISUAL_ONLY', "Visual", "Visual")], default='CUTOUT')
    offroad_roof_rack_enabled: bpy.props.BoolProperty(name="Roof Rack", default=True)
    offroad_spare_wheel_mount: bpy.props.BoolProperty(name="Spare Wheel", default=True)

class SportyProperties(bpy.types.PropertyGroup):
    sporty_spoiler_type: bpy.props.EnumProperty(name="Spoiler", items=[('NONE', "None", "None"), ('LIP', "Lip", "Lip"), ('WING_LOW', "Wing", "Wing"), ('DUCKTAIL', "Duck", "Duck")], default='WING_LOW')
    sporty_front_splitter_enabled: bpy.props.BoolProperty(name="Splitter", default=True)
    sporty_rear_diffuser_enabled: bpy.props.BoolProperty(name="Diffuser", default=True)
    sporty_side_vents_enabled: bpy.props.BoolProperty(name="Side Vents", default=True)
    sporty_side_vent_mode: bpy.props.EnumProperty(name="Side Vent Mode", items=[('CUTOUT', "Cutout", "Cut"), ('VISUAL_ONLY', "Visual", "Visual")], default='VISUAL_ONLY')
    sporty_hood_scoops_enabled: bpy.props.BoolProperty(name="Hood Scoops", default=True)
    sporty_hood_scoop_mode: bpy.props.EnumProperty(name="Hood Scoop Mode", items=[('CUTOUT', "Cutout", "Cut"), ('VISUAL_ONLY', "Visual", "Visual")], default='VISUAL_ONLY')

class DailyProperties(bpy.types.PropertyGroup):
    daily_body_variant: bpy.props.EnumProperty(name="Variant", items=[('HATCHBACK', "Hatch", "Hatch"), ('SEDAN', "Sedan", "Sedan"), ('STATION_WAGON', "Wagon", "Wagon")], default='HATCHBACK')
    daily_grille_style: bpy.props.EnumProperty(name="Grille", items=[('CLEAN_MODERN', "Modern", "Modern"), ('CLASSIC_SLATS', "Slats", "Slats"), ('CLOSED_EV', "EV", "EV")], default='CLEAN_MODERN')
    daily_grille_mode: bpy.props.EnumProperty(name="Grille Mode", items=[('CUTOUT', "Cutout", "Cut"), ('VISUAL_ONLY', "Visual", "Visual")], default='CUTOUT')
    daily_mirror_caps_enabled: bpy.props.BoolProperty(name="Mirrors", default=True)
    daily_door_lines_enabled: bpy.props.BoolProperty(name="Door Lines", default=True)

class UltraSportProperties(bpy.types.PropertyGroup):
    ultrasport_wheel_arch_vents: bpy.props.EnumProperty(name="Arch Vents", items=[('NONE', "None", "None"), ('LOUVERS', "Louvers", "Louvers"), ('OPEN_TOP', "Open", "Open")], default='LOUVERS')
    ultrasport_arch_vent_mode: bpy.props.EnumProperty(name="Arch Vent Mode", items=[('CUTOUT', "Cutout", "Cut"), ('VISUAL_ONLY', "Visual", "Visual")], default='CUTOUT')
    ultrasport_wing_type: bpy.props.EnumProperty(name="GT Wing", items=[('SWAN_NECK', "Swan", "Swan"), ('ACTIVE_AERO', "Active", "Active"), ('CENTER_FIN', "Fin", "Fin")], default='SWAN_NECK')
    ultrasport_roof_scoop_enabled: bpy.props.BoolProperty(name="Roof Scoop", default=True)
    ultrasport_roof_scoop_mode: bpy.props.EnumProperty(name="Roof Scoop Mode", items=[('CUTOUT', "Cutout", "Cut"), ('VISUAL_ONLY', "Visual", "Visual")], default='CUTOUT')
    ultrasport_aero_canards_enabled: bpy.props.BoolProperty(name="Canards", default=True)

    ui_tab: bpy.props.EnumProperty(name="UI Tab", items=[('DESIGN', "Design", ""), ('CUSTOMIZE', "Accessories", ""), ('HARDWARE', "Hardware", ""), ('PRINT_3D', "3D Print", "")], default='DESIGN')

    body_style: bpy.props.EnumProperty(
        name="Body Style", items=[
            ('SUV', "SUV / Off-Road", ""), ('OFFROAD', "Off-Road Crawler", ""),
            ('SPORTY', "Sporty Coupe", ""), ('DAILY', "Daily Hatch", ""),
            ('ULTRA_SPORT', "Hyper Sport", ""), ('PICKUP', "Pickup Truck", ""),
            ('MUSCLE', "Classic Muscle", ""), ('BUGGY', "RC Buggy", ""),
        ], default='SUV'
    )
    
    length_cm: bpy.props.FloatProperty(name="Length (mm)", default=300.0, min=100.0, max=1000.0, update=lambda s, c: validate_dimensions(s))
    width_cm: bpy.props.FloatProperty(name="Width (mm)", default=150.0, min=50.0, max=500.0, update=lambda s, c: validate_dimensions(s))
    height_cm: bpy.props.FloatProperty(name="Height (mm)", default=110.0, min=30.0, max=400.0, update=lambda s, c: validate_dimensions(s))
    wall_thickness_cm: bpy.props.FloatProperty(name="Wall Thickness (mm)", default=2.5, min=0.8, max=10.0, update=lambda s, c: validate_dimensions(s))
    ground_clearance_cm: bpy.props.FloatProperty(name="Ground Clearance (mm)", default=20.0, min=0.0, max=150.0, update=lambda s, c: validate_dimensions(s))
    
    wheel_count: bpy.props.EnumProperty(name="Wheel Count", items=[('2', "2", ""), ('3', "3", ""), ('4', "4", ""), ('6', "6", "")], default='4')
    trike_layout: bpy.props.EnumProperty(name="Trike Layout", items=[('1_FRONT_2_REAR', "1F 2R", ""), ('2_FRONT_1_REAR', "2F 1R", "")], default='2_FRONT_1_REAR')
    active_axle_2wheel: bpy.props.EnumProperty(name="Active Axle", items=[('REAR', "Rear", ""), ('FRONT', "Front", "")], default='REAR')
    unused_wheel_arch_mode: bpy.props.EnumProperty(name="Unused Axle Mode", items=[('SMOOTH_WALL', "Smooth", ""), ('AESTHETIC_PANEL', "Panel", "")], default='AESTHETIC_PANEL')
    
    front_overhang_cm: bpy.props.FloatProperty(name="Front Overhang (mm)", default=60.0, min=10.0, max=250.0, update=lambda s, c: validate_dimensions(s))
    rear_overhang_cm: bpy.props.FloatProperty(name="Rear Overhang (mm)", default=60.0, min=10.0, max=250.0, update=lambda s, c: validate_dimensions(s))
    wheelbase_cm: bpy.props.FloatProperty(name="Wheelbase 1 (mm)", default=180.0, min=50.0, max=800.0, update=lambda s, c: validate_dimensions(s))
    wheelbase_2_cm: bpy.props.FloatProperty(name="Wheelbase 2 (mm)", default=120.0, min=50.0, max=500.0, update=lambda s, c: validate_dimensions(s))
    front_track_width_cm: bpy.props.FloatProperty(name="Front Track (mm)", default=140.0, min=40.0, max=450.0, update=lambda s, c: validate_dimensions(s))
    rear_track_width_cm: bpy.props.FloatProperty(name="Rear Track (mm)", default=140.0, min=40.0, max=450.0, update=lambda s, c: validate_dimensions(s))
    
    wheel_diameter_cm: bpy.props.FloatProperty(name="Wheel Dia (mm)", default=65.0, min=20.0, max=150.0, update=lambda s, c: validate_dimensions(s))
    wheel_width_cm: bpy.props.FloatProperty(name="Tire Width (mm)", default=26.0, min=5.0, max=60.0, update=lambda s, c: validate_dimensions(s))
    arch_clearance_cm: bpy.props.FloatProperty(name="Arch Clearance (mm)", default=5.0, min=1.0, max=20.0, update=lambda s, c: validate_dimensions(s))

    exhaust_style: bpy.props.EnumProperty(
        name="Egzoz Çıkışı",
        items=[
            ('NONE', "Yok", "Yok"),
            ('SINGLE_ROUND', "Tek Yuvarlak", "Tek Yuvarlak Çıkış"),
            ('DUAL_ROUND', "Çift Yuvarlak", "Çift Yuvarlak Çıkış"),
            ('QUAD_SPORT', "Dörtlü Sport", "Dörtlü Egzoş Çıkışı"),
            ('SQUARE_SINGLE', "Tek Köşeli", "Tek Köşeli Difüzör Çıkışı"),
            ('SQUARE_DUAL', "Çift Köşeli", "Çift Köşeli Difüzör Çıkışı"),
            ('SIDE_PIPES', "Yan Borular", "Marşpiyel Altı Yan Borular")
        ],
        default='DUAL_ROUND'
    )
    exhaust_mode: bpy.props.EnumProperty(name="Egzoz Modu", items=[('CUTOUT', "Kesim / Oyuk", "Şaside Boşluk Aç"), ('VISUAL_ONLY', "Görsel (3D Baskı Birlik)", "Gövdere Bütünleşik Çıkıntı")], default='VISUAL_ONLY')
    
    # 2) Arka Spoiler / Kanat
    spoiler_type: bpy.props.EnumProperty(
        name="Arka Spoiler",
        items=[
            ('NONE', "Yok", "Yok"),
            ('LIP_SUBTLE', "Subtle Lip (Dudak)", "Hafif Bagaj Üstü Çıkıntı"),
            ('GT_WING', "GT Kanat", "Destek Ayaklı Yüksek GT Kanat"),
            ('DUCKTAIL', "Ducktail (Ördek Kuyruğu)", "Klasik Ducktail Formu"),
            ('ROOF_SPOILER', "Tavan Spoileri (Hatch/SUV)", "Arka Cam Üstü Tavan Kanatçığı")
        ],
        default='GT_WING'
    )
    
    # 3) Ön Panjur, Kaput Hava Girişi ve Yan Aynalar
    front_grille_style: bpy.props.EnumProperty(
        name="Ön Panjur",
        items=[
            ('NONE', "Yok", "Yok"),
            ('HONEYCOMB', "Petek (Honeycomb)", "Sportif Petek Izgara"),
            ('VERTICAL_SLATS', "Dikey Çitalar", "Klasik / SUV Dikey Izgara"),
            ('HORIZONTAL_EV', "Kapalı / EV Panjur", "Modern Elektrikli Araç Izgarasız Form")
        ],
        default='HONEYCOMB'
    )
    front_grille_mode: bpy.props.EnumProperty(name="Panjur Modu", items=[('CUTOUT', "Havalandırma Delikli", "Izgara Delikleri Aç"), ('VISUAL_ONLY', "Kabartma / Görsel", "Yüzey Üstü Kabartma")], default='VISUAL_ONLY')
    
    hood_scoop_style: bpy.props.EnumProperty(
        name="Kaput Hava Girişi",
        items=[
            ('NONE', "Yok", "Yok"),
            ('TURBO_SCOOP', "Turbo Kaput Kabartması", "Ortadan Yüksek Turbo Scoop"),
            ('DUAL_VENTS', "Çift Hava Kanalı (Vents)", "Yan yana İki Hava Giriş Kanalı"),
            ('SUPERCHARGER', "Supercharger Blown", "Motor Üstü Kompresör Çıkıntısı")
        ],
        default='TURBO_SCOOP'
    )
    hood_scoop_mode: bpy.props.EnumProperty(name="Kaput Giriş Modu", items=[('CUTOUT', "Hava Kanalı (Açık)", "Kaputa Delik Aç"), ('VISUAL_ONLY', "Kabartma", "Yüzey Kabartması")], default='VISUAL_ONLY')
    
    side_mirrors_enabled: bpy.props.BoolProperty(name="Yan Aynalar", default=True)
    door_handles_enabled: bpy.props.BoolProperty(name="Kapı Kolları", default=True)
    
    # 4) SUV / Pickup Tavan Portbagaj Rayları
    roof_rails_enabled: bpy.props.BoolProperty(name="Tavan Portbagaj Rayları (SUV/Pickup)", default=True)
    roof_rack_crossbars: bpy.props.BoolProperty(name="Portbagaj Enine Barlar", default=True)
    
    # 5) Ön Tampon Hava Girişleri (Front Bumper Air Intakes)
    front_bumper_air_intake_style: bpy.props.EnumProperty(
        name="Ön Tampon Hava Girişi Stili",
        items=[
            ('NONE', "Yok", "Hava girişi yok"),
            ('DUAL_CIRCULAR', "Çift Yuvarlak", "Simetrik çift yuvarlak hava kanalı"),
            ('QUAD_SLOT', "Dörtlü Slot", "Dörtgen slotlu agresif hava girişi"),
            ('HONEYCOMB_MESH', "Petek Mesh", "Petek desenli aerodinamik mesh"),
            ('NACA_DUCT', "NACA Kanalı", "NACA profilli düşük sürüklü hava girişi"),
        ],
        default='DUAL_CIRCULAR'
    )
    front_bumper_air_intake_mode: bpy.props.EnumProperty(
        name="Ön Tampon Hava Girişi Modu",
        items=[('CUTOUT', "Kesim / Delikli", "Şasideye delik açar"), ('VISUAL_ONLY', "Görsel / Kabartma", "Yüzey üstü kabartma")],
        default='VISUAL_ONLY'
    )
    front_bumper_air_intake_size_cm: bpy.props.FloatProperty(
        name="Hava Girişi Boyutu (mm)",
        default=35.0, min=10.0, max=100.0,
        description="Ön tampon hava girişlerinin genişliği/yüksekliği"
    )

    # 6) Yan Gövde Aerodinamik Hatları (Side Body Aero Lines)
    side_body_aero_line_style: bpy.props.EnumProperty(
        name="Yan Gövde Aero Hat Stili",
        items=[
            ('NONE', "Yok", "Yan hat yok"),
            ('SHARP_CHARACTER_LINE', "Keskin Karakter Hattı", "Gövde boyunca keskin aerodinamik hat"),
            ('DUAL_SIDE_SCOOPS', "Çift Yan Scoop", "Ön ve arka karga çift hava kanalı"),
            ('AIR_CURTAIN_CHANNEL', "Air Curtain Kanalı", "Tekerlek önü hava pardi kanalı"),
            ('SIDE_SKIRT_VENTS', "Yan Etek Delikleri", "Yan etek boyunca havalandırma delikleri"),
        ],
        default='SHARP_CHARACTER_LINE'
    )
    side_body_aero_line_mode: bpy.props.EnumProperty(
        name="Yan Gövde Aero Hat Modu",
        items=[('CUTOUT', "Kesim / Oyuk", "Gövdeye delik/oyuk açar"), ('VISUAL_ONLY', "Görsel / Kabartma", "Yüzey üstü keskin kabartma")],
        default='VISUAL_ONLY'
    )
    side_body_aero_line_depth_cm: bpy.props.FloatProperty(
        name="Aero Hat Derinliği (mm)",
        default=8.0, min=2.0, max=25.0,
        description="Yan gövde aerodinamik hatlarının derinliği"
    )

    sensor_cutout_type: bpy.props.EnumProperty(name="Sensor Mount", items=[('NONE', "None", ""), ('HCSR04_ULTRASONIC', "Ultrasonic", ""), ('CAMERA_LENS', "Camera Lens", ""), ('CUSTOM_RECT', "Rectangular", "")], default='HCSR04_ULTRASONIC')
    chassis_mount_type: bpy.props.EnumProperty(name="Chassis Mount", items=[('NONE', "None", ""), ('BODY_POSTS', "Body Posts", ""), ('MAGNET_POCKETS', "Magnets", ""), ('SNAP_TABS', "Snap Tabs", "")], default='MAGNET_POCKETS')

    ghost_preview_enabled: bpy.props.BoolProperty(name="Ghost Preview", default=True)
    show_reference_wheels: bpy.props.BoolProperty(name="Reference Wheels", default=True)
    show_arduino_chassis_box: bpy.props.BoolProperty(name="Arduino Chassis Box", default=True)

def update_printer_preset(self, context):
    presets = {
        '180x180x180': (180.0, 180.0, 180.0),
        '220x220x250': (220.0, 220.0, 250.0),
        '256x256x256': (256.0, 256.0, 256.0),
        '300x300x320': (300.0, 300.0, 320.0),
        '350x350x350': (350.0, 350.0, 350.0),
    }
    if self.printer_preset in presets:
        bx, by, bz = presets[self.printer_preset]
        self.bed_x_cm = bx
        self.bed_y_cm = by
        self.bed_z_cm = bz

def update_bed_dimensions(self, context):
    # If user manually changes bed dimensions, switch preset to CUSTOM if it doesn't match current preset
    presets = {
        '180x180x180': (180.0, 180.0, 180.0),
        '220x220x250': (220.0, 220.0, 250.0),
        '256x256x256': (256.0, 256.0, 256.0),
        '300x300x320': (300.0, 300.0, 320.0),
        '350x350x350': (350.0, 350.0, 350.0),
    }
    current = presets.get(self.printer_preset)
    if current != (self.bed_x_cm, self.bed_y_cm, self.bed_z_cm):
        if self.printer_preset != 'CUSTOM':
            self.printer_preset = 'CUSTOM'

    printer_preset: bpy.props.EnumProperty(
        name="Printer Preset",
        items=[
            ('180x180x180', "180 × 180 × 180 mm (Kompakt)", ""),
            ('220x220x250', "220 × 220 × 250 mm (Standart)", ""),
            ('256x256x256', "256 × 256 × 256 mm (Orta-Büyük)", ""),
            ('300x300x320', "300 × 300 × 320 mm (Geniş)", ""),
            ('350x350x350', "350 × 350 × 350 mm (XL)", ""),
            ('CUSTOM', "Özel Boyut (Manuel mm)", ""),
        ],
        default='256x256x256',
        update=update_printer_preset
    )
    bed_x_cm: bpy.props.FloatProperty(name="Bed X (mm)", default=256.0, min=50.0, max=1000.0, update=update_bed_dimensions)
    bed_y_cm: bpy.props.FloatProperty(name="Bed Y (mm)", default=256.0, min=50.0, max=1000.0, update=update_bed_dimensions)
    bed_z_cm: bpy.props.FloatProperty(name="Bed Z (mm)", default=250.0, min=50.0, max=1000.0, update=update_bed_dimensions)
    
    split_mode: bpy.props.EnumProperty(
        name="Split Mode",
        items=[
            ('NONE', "Tek Parça", "Tek parça gövde"),
            ('SPLIT_FRONT_REAR', "Ön / Arka", "Ön ve Arka Olarak Böl"),
            ('SPLIT_4_PARTS', "4 Parça", "4 Parçaya Böl")
        ],
        default='NONE'
    )
    split_parts: bpy.props.IntProperty(name="Split Parts", default=2, min=2, max=6)
    pin_diameter: bpy.props.FloatProperty(name="Pin Diameter (mm)", default=5.0, min=1.0, max=20.0)
    pin_tolerance: bpy.props.FloatProperty(name="Pin Tolerance (mm)", default=0.25, min=0.05, max=1.0, precision=2)
    bed_preset: bpy.props.EnumProperty(
        name="Bed Preset",
        items=[
            ('STANDARD', "Standart (220x220)", "Standart Tablalar"),
            ('LARGE', "Büyük (300x300)", "Geniş Tablalar"),
            ('CUSTOM', "Özel", "Özel Boyut")
        ],
        default='STANDARD'
    )
    joint_type: bpy.props.EnumProperty(name="Joint Mechanism", items=[('DOWEL_PINS', "Dowel Pins", ""), ('LAP_JOINT', "Lap Joint", ""), ('FLAT_CUT', "Flat Cut", "")], default='DOWEL_PINS')
    joint_tolerance_mm: bpy.props.FloatProperty(name="Tolerance (mm)", default=0.25, min=0.05, max=1.0, precision=2)

