# Glovebox Telemanipulator: Concept CAD (Stages 1 to 3)

Concept-level geometry for the winternship proposal: a 5-DOF arm with a 3-claw gripper inside a glovebox, driven by pull-pull cables in sheaths from a motor pack **outside** the back wall. Nothing powered sits inside the box.

This is a **concept model for layout, reach, and BOM**, not a production design. Wall thicknesses, bearings, fasteners, and tolerances are placeholders.

## Folder layout

| Folder / file | What it is |
|---|---|
| `out/stage1/` | Bare arm: one STL per part, the glovebox reference envelope, and a 4-pose reach study (`POSE_STUDY.png`) |
| `out/stage2/` | Cable drive: capstan pulleys, telescope idlers, cables, sheaths, cable stops, sealed wall bulkhead |
| `out/stage3/` | Drive pack outside the wall: NEO stand-ins, MAXPlanetary stand-ins, capstan drums, frame, outside sheaths. `FULL_SYSTEM_home_pose.stl` is everything in one file |
| `out/TORQUE_BUDGET_preliminary.csv` | First-pass gravity/torque check that sets the gear ratios |
| `out/BOM_starter.csv` | Priced REV hardware plus TBD lines for custom parts |
| `*.py`, `zr.c` | Parametric source (Python + numpy) and a tiny C renderer for the previews |

## Importing into Onshape

1. In an Onshape document, choose **Import** and upload the STLs you want. When asked, set units to **millimeters**.
2. Make an Assembly and insert the imported parts. **Every STL is already in shared assembly coordinates**, so fix each one at the origin and they line up. You don't need to mate anything for the layout to be correct.
3. **Replace the motor stand-ins with REV's real NEO model.** Insert it from REV's public Onshape document (linked on the REV product page) and place it at the stand-in's position: shaft axis along +X, motor face where the grey cylinder starts.
4. STLs import into Onshape as mesh parts. They're good for layout, screenshots, and checking interference by eye, but you can't edit them. Rebuild the parts you keep as native Onshape features, using these files as a guide.

## Coordinate system

- Units: mm. Z is up. The glovebox floor is at z = 0.
- The arm reaches toward **-Y** (the front window and glove ports). The back wall's inner face is at y = +200, and its outer face is at y = +212.
- The arm base is centered at (0, 80, 0). The shoulder axis is at z = 320.

## Joints

| Joint | Motion | Drive | Gearbox (MAXPlanetary) |
|---|---|---|---|
| J1 | Base yaw | Turntable rim is the capstan (r = 75 mm) | 5:1 x 5:1 |
| J2 | Shoulder pitch | r = 45 mm capstan on the axle | 5:1 x 5:1 |
| J3 | Telescope, 0 to 200 mm | Cable loop over 2 idlers, anchored to inner stage | 4:1 x 3:1 |
| J4 | Wrist pitch | r = 17 mm capstan | 4:1 x 3:1 |
| J5 | Wrist roll | Roll flange is the capstan (r = 28 mm) | 4:1 x 3:1 |
| Grip | 3-claw close | One cable down the hollow roll axis, spring return | 4:1 x 3:1 |

There are 11 sheathed cable runs (2 per joint, 1 for the gripper), and all of them pass through the bulkhead in the back wall.

## Assumptions (replace after glovebox research)

- **Glovebox interior:** 36 W x 30 D x 30 H in (900 x 760 x 750 mm). Glove ports are 8 in diameter.
- **Payload:** 1 kg at the gripper, standing in for a "human-range one-handed" load.
- **Cable efficiency:** 50%, a conservative allowance for sheath friction.
- **Usable NEO torque:** 0.5 N·m continuous at the motor, about 20 A. REV lists empirical stall at 2.6 N·m / 105 A.
- **MAXPlanetary geometry:** approximate (57 mm square body, 25.4 mm per stage). Check against REV's drawing.

## Known gaps / next steps

1. **Shoulder holding load.** Holding the arm up at stall heats the motor. Add the brake cartridge (in the BOM) or a counterbalance spring.
2. **Joint coupling.** Cables crossing the shoulder and telescope change length slightly as those joints move. Sheaths absorb most of this; quantify it in the motion study.
3. **Mesh only.** Replace these with native Onshape or Fusion parts before running FEA.
4. **Telescope bearings and stop blocks** are not modeled yet.

## Regenerating

You need Python 3 with numpy and Pillow, plus gcc for the preview renderer.

```bash
gcc -O3 -o zr zr.c -lm
python3 stage1.py && python3 stage2.py && python3 stage3.py && python3 budget.py
```

All dimensions live in the `P` dictionary at the top of `arm.py`. Change one value and rerun the scripts to regenerate every file. Poses are set in `stage1.py`.
