# RC Body Generator — Parametric 3D-Printable Car Body Add-on for Blender 5.1

A parametric **Blender 5.1 (`bpy`)** add-on built for custom DIY RC car and robotics chassis projects. It allows makers and engineers to generate, customize, and export 3D-printable vehicle shells in real-world millimeter dimensions.

## Key Features

- **Multiple Vehicle Styles:** Generate parametric body shells across distinct body types including **SUV / Off-Road, Ultra Sport / Coupe, Pickup Truck, Buggy, Muscle, and Daily/Sedan** profiles.
- **3D-Printing First Architecture:**
  - **Zero-Support Optimized Geometry:** Designed with clean manifold surfaces and print-friendly angles to minimize or eliminate support material.
  - **Customizable Chassis Mounting Points:** Adjust wheelbase, track width, wheel arches, and mounting interfaces to fit custom DIY or standard Arduino/T3 RC chassis.
  - **Multi-Part Splitting & Alignment Pins:** Automatically split large bodies to fit standard 3D printer build plates (with built-in bed presets) complete with alignment pins and sockets.
- **Modular Vehicle Accessories:** Toggle and configure parametric exhausts, rear spoilers, front grilles, hood scoops, side mirrors, and roof racks.
- **True Millimeter Workflow:** Built-in unit scaling (`1 Blender unit = 1 m` mapped directly to `mm` inputs) for accurate STL export ready for slicing.

## Requirements

- **Blender 5.1** or newer
- Python (`bpy` environment bundled with Blender)

## Installation

1. Download or clone this repository into your Blender add-ons directory:
   ```bash
   git clone [https://github.com/NaimKanbur/rc_body_generator.git](https://github.com/NaimKanbur/rc_body_generator.git)
