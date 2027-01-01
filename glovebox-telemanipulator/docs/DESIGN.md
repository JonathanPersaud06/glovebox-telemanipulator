# Glovebox telemanipulator design document

Updated January 1, 2027 · Live viewer: [index.html](../index.html)

## Overview

This is the design record for a low-cost glovebox telemanipulator, built as a digital prototype: a native Fusion 360 model with five driven joints, a recorded motion study, static stress FEA at the worst-case load, a torque budget, a 4-sheet electrical design with a hardwired E-stop, a teleoperation concept using a wired Xbox controller, a priced BOM, and a browser-based kinematics viewer.

**Problem.** Glovebox work is slow, tiring and hard on the body. LANL reports repetitive-strain injuries rising with time spent in gloveboxes, and a torn glove is a contamination risk. Commercial telemanipulators and research cobot setups solve this, but they cost tens of thousands of dollars per arm.

**Goal.** A 5-axis arm with a 3-claw gripper that a person drives from outside the box. It is built from off-the-shelf FRC parts, targets under $5,000 in hardware, and is cheap enough that a contaminated arm can be retired rather than decontaminated. The same arm and motor pack are meant to move to a mobile rescue robot in a later phase.

**Status at a glance**

| Item | Status |
| --- | --- |
| Concept CAD (arm, cable drive, motor pack) | Done (mesh model) |
| Native Fusion model with 5 joints | Done (scripted build) |
| Reach study and motion animations | Done |
| Static stress FEA | Done: minimum safety factor about 57 |
| Torque budget | Done, updated with Fusion masses |
| Electronics selection | Done (motors, controllers, brake) |
| Wiring and power schematic | Done: 4 sheets, wire list, parts list (Rev B) |
| Operator control concept | Done: wired Xbox controller, dead-man enable, pseudocode |
| Browser kinematics viewer | Done: `index.html` in this repository |
| Priced BOM | Done for REV hardware; custom parts TBD |

## Design basis and assumptions

The reviewer gave no facility-specific numbers, so the design assumes human-centered glovebox operation. Every value below is a parameter in the model and can be changed.

| Parameter | Value used | Basis |
| --- | --- | --- |
| Glovebox interior | 36 W × 30 D × 30 H in (900 × 760 × 750 mm) | Typical small lab glovebox (assumption) |
| Glove ports | 8 in diameter, two on the front wall | Common port size (assumption) |
| Payload | 1 kg at full reach | Worst case for a one-handed object at the far edge of the box |
| Drive location | All motors and electronics outside the box | Glovebox practice: only cables cross the boundary |
| Cable efficiency | 50% | Conservative allowance for sheath friction |
| Usable motor torque | 0.5 N·m continuous per NEO (\~20 A) | REV lists 2.6 N·m empirical stall at 105 A |
| Precision target | Millimeter level | Enough for vials, tools and switches |

## Design approach

The system has three parts: a passive arm inside the box, a cable drive that crosses the wall through a sealed plate, and a motor pack outside the wall. Nothing powered is inside containment.

![Concept model: arm inside the box, cable sheaths through the back wall, motor pack outside](img/cad_concept_full_system.png)

The motor pack pulls cables through the sealed plate; inside the box, those cables turn a pulley at each joint.

**Arm (inside the box).** A rotating base, a column, a shoulder, a two-stage telescoping arm, a wrist with pitch and roll, and a 3-claw gripper. Three joints place the gripper and two orient it; without the wrist the claw could not square up to a part. The arm bolts to the floor 120 mm in front of the back wall.

| Joint | Motion | Range | Drive at the joint |
| --- | --- | --- | --- |
| J1 | Base yaw | ±120° | Turntable rim is the pulley (r = 75 mm) |
| J2 | Shoulder pitch | −40° (down) to +60° (up) | 45 mm radius pulley on the axle |
| J3 | Telescope | 0–200 mm | Cable loop over two idlers, anchored to the inner stage |
| J4 | Wrist pitch | ±90° | 17 mm radius pulley on the wrist axle |
| J5 | Wrist roll | ±180° | Roll flange is the pulley (r = 28 mm) |
| Gripper | 3-claw close | Open/close | One cable down the hollow roll axis, spring return |

**Cable drive.** Each joint is driven pull-pull: two cables wrap its pulley in opposite directions, so one cable pulls the joint each way. The cables run inside flexible sheaths, like bicycle brake cables, so they can bend across the moving joints without changing the drive. All 11 sheaths (two per joint, one for the gripper) run down the back of the column and through ferrules in a gasketed plate in the back wall.

**Motor pack (outside the wall).** Six identical modules on two shelves: a NEO 2.0 motor, a MAXPlanetary gearbox, and a cable drum on the output shaft. The motors can be serviced or swapped without opening containment, and the drive pack unclips from the cables at the wall.

**Why this layout.** Keeping drives outside is standard glovebox practice, and here it also removes most radiation and contamination concerns from the electronics. The only parts inside the box are passive aluminum and steel, which is what makes the arm cheap enough to treat as replaceable.

## Analysis

Every joint fits inside its motor budget with 1 kg at full reach; the shoulder is the limiting joint at 67%.

**Reach study.** The arm was posed at four positions inside the glovebox envelope: home, full forward reach, a floor pick near the front wall, and a high reach to one side. The gripper reaches the floor near the front wall (the floor-pick pose puts the fingertips about 22 mm above the floor). Joint limits alone do not keep the arm inside the box: the browser viewer shows that with the arm level and straight ahead, the fingertips reach the window plane at about 175 mm of telescope travel, and that yaw past about 70° with the arm level reaches a side wall. Pose-dependent soft limits in the controller handle this (see Operator control). The first version of the arm went through the front window of a 24 in deep box, which is why the envelope is now 30 in deep and the fixed arm stage is 280 mm long.

**Torque budget.** The arm parts the shoulder lifts weigh 2.11 kg in the Fusion model (outer stage 0.78 kg, steel inner stage 0.86 kg, wrist 0.23 kg, roll and gripper 0.24 kg). Each joint was checked at its worst case: arm horizontal with the telescope out 200 mm for the shoulder and wrist, arm pointing straight up for the telescope.

| Joint | Worst-case load | Gear ratio | Motor torque needed | Share of 0.5 N·m budget |
| --- | --- | --- | --- | --- |
| J2 Shoulder | 12.5 N·m | 25:1 | 0.33 N·m | 67% |
| J3 Telescope | 53 N push | 12:1 | 0.13 N·m | 26% |
| J4 Wrist pitch | 1.0 N·m | 12:1 | 0.10 N·m | 20% |
| Gripper | 40 N cable tension | 12:1 | 0.07 N·m | 13% |
| J1 Base yaw | 2.3 N·m | 25:1 | 0.04 N·m | 8% |
| J5 Wrist roll | 0.5 N·m | 12:1 | 0.04 N·m | 7% |

Motor torque needed = joint load × (drum radius ÷ joint pulley radius) ÷ gear ratio ÷ 0.5 cable efficiency. At 20:1 the shoulder used 82% of its budget, so it was raised to 25:1 and given a holding brake. The telescope load includes an assumed 30 N of slide friction; the yaw load assumes 2 rad/s² acceleration plus 1 N·m of bearing friction.

## Simulation results

The arm passes every structural and motor check at the worst case, so the Fusion phase is complete. The structure has a minimum safety factor of about 57; the shoulder motor, at 67% of its continuous budget, is the limiting part.

| Check (worst case) | Value | Allowable | Share of allowable |
| --- | --- | --- | --- |
| Peak von Mises stress | 4.83 MPa | 137.5 MPa (yield ÷ 2) | 4% |
| Gripper deflection | 0.27 mm | 1 mm sag budget (assumed) | 27% |
| J2 shoulder motor torque | 0.33 N·m | 0.5 N·m per NEO | 67% |
| J3 telescope motor torque | 0.13 N·m | 0.5 N·m | 26% |
| J4 wrist motor torque | 0.10 N·m | 0.5 N·m | 20% |

The structure is far stronger than it needs to be, while the shoulder motor sits closest to its limit. Lightening the arm would lower the shoulder load, but it is an optimization, not a blocker.

| Study item | Value |
| --- | --- |
| Software | Fusion 360 Static Stress (Autodesk Nastran solver), linear |
| Pose solved | Telescope out 200 mm; shoulder about 12° above horizontal, wrist tilted up |
| Loads | Gravity on all parts plus 9.81 N (1 kg) down on the palm face |
| Constraint | Base plate bottom face fixed |
| Contacts | 10 bonded contacts between the links |
| Mesh | 10,076 parabolic tetrahedra, 19,252 nodes |
| Load check | 109.2 N applied, 109.2 N reacted at the base |
| Minimum safety factor | About 57 (275 MPa yield ÷ 4.83 MPa); Fusion’s plot caps at 8 and shows every part above it |
| Peak stress location | Column top plate at the clevis corner (x 27.5, y 55, z 232 mm) |
| Maximum displacement | 0.27 mm at the gripper tips |

Displacement grows steadily along the arm to 0.27 mm at the gripper tips:

![Fusion displacement plot: 0 mm at the base rising to 0.27 mm at the gripper](img/fea_displacement.png)

Stress stays under 5 MPa everywhere; the highest values are along the top of the outer arm stage near the shoulder and at the column top plate:

![Fusion von Mises stress plot: maximum 4.832 MPa at the column top plate near the shoulder clevis](img/fea_von_mises_stress.png)

**Notes on the results.**

- The solved pose sits about 12° above horizontal. Fully horizontal raises the shoulder moment by roughly 3%, which does not change any result.
- The peak stress is at a sharp inside corner where two plates meet. A real part with a fillet would see less, so 4.83 MPa is conservative.
- At 67% the shoulder motor would draw about 13 A to hold the arm out (0.33 N·m ÷ 0.025 N·m/A). The brake cartridge removes that holding current, and the electronics design sizes the J2 current limit around it.

## Electronics

All electronics sit outside the glovebox, on or next to the motor pack. The full package is in [`electrical/`](electrical/): a 4-sheet schematic (PDF), a numbered wire list and an electrical parts list. It is a drawn wiring diagram at Rev B, not a KiCad project, and has not had an independent review.

| Sheet | Contents |
| --- | --- |
| 1 · System overview | Everything powered is outside the box; only sheathed cable crosses the wall |
| 2 · Power and safety | 12 V 50 A supply, 50 A breaker, main contactor K2, six fused branches (20–40 A), latching E-stop relay K1 |
| 3 · Motor channel (×6) | SPARK MAX, NEO 2.0, MAXPlanetary gearbox, cable drum, AS5600 absolute encoder on the drum shaft |
| 4 · Controller | ESP32-DevKitC, 3.3 V → 5 V level shifters, TCA9548A I²C mux for the six encoders, isolated USB link |

![Electrical sheet 1: system overview](img/electrical_sheet1.png)

**Safety chain.** Pressing START latches relay K1, which closes the main contactor K2 and powers the six motor controllers. The E-stop opens K1 and K2 and removes drive power; releasing it does nothing until START is pressed again. The ESP32 only reads the E-stop state and cannot override or reset it.

**Motor control.** The ESP32 sends each SPARK MAX a servo-style PWM command (1000–2000 µs, 1500 µs = stop). Each controller's smart current limit is set per joint (8–30 A); the gripper's 8 A limit caps grip force. The shoulder brake cartridge is mechanical and needs no wiring. Pull-down resistors on the PWM lines mean no pulses, and no motion, whenever the ESP32 is off or rebooting.

| Component | REV part | Qty | Role |
| --- | --- | --- | --- |
| NEO 2.0 Brushless Motor | REV-21-1653 | 6 | One per joint plus the gripper |
| [SPARK MAX Motor Controller](https://revrobotics.com/rev-11-2158) | REV-11-2158 | 6 | ESC for each motor; PWM command from the ESP32 |
| MAXPlanetary 1:1 Brake Cartridge | REV-21-2131 | 1 | Holds the shoulder against gravity so its motor is not stalled while holding |

Open items to check at bring-up: regenerative voltage spikes when the motors brake (set ramp limits first), and encoder cable length (keep each run at 1 m or less).

## Operator control

The operator drives the arm with a recycled, wired Xbox controller. Wired, not Bluetooth, because radios are often restricted in secure facilities.

**Signal path.** Xbox controller (USB) → laptop running a short Python script → USB isolator → ESP32 → PWM to the six SPARK MAX controllers.

| Input | Action |
| --- | --- |
| Hold LB | Enable (dead-man switch): the arm moves only while it is held |
| Left stick ← → / ↑ ↓ | J1 base yaw / J2 shoulder |
| Right stick ↑ ↓ | J3 telescope in / out |
| Right stick ← → | J5 wrist roll |
| D-pad ↑ ↓ | J4 wrist pitch |
| RT / LT | Gripper close / open (force capped by current limit) |
| A / B | Precision mode (25% speed) / software stop |

Sticks command joint speed, not position; a centered stick holds the joint. If the ESP32 receives no packet for 200 ms, every joint stops. The hardwired E-stop stays independent of all software.

```text
# Laptop: teleop.py, every 20 ms (50 Hz)
pad = read_xbox()
cmd = [pad.LX, pad.LY,           # J1 yaw, J2 shoulder
       pad.RY, pad.DPAD_Y,       # J3 telescope, J4 wrist
       pad.RX, pad.RT - pad.LT]  # J5 roll, gripper
cmd = deadband(cmd, 0.08)
if pad.A_pressed: precision = not precision
cmd = cmd * (0.25 if precision else 1.0)
if not pad.LB or pad.B: cmd = zeros(6)
serial.write(packet(seq, cmd))

// ESP32 firmware, every 5 ms
on_packet(pkt):  cmd = pkt.cmd;  last_rx = now()
loop:
  if now() - last_rx > 200 ms or estop_pressed():
      cmd = zeros(6)               // fail safe: hold
  for j in 0..5:
      pos = encoder[j].angle()     // AS5600 via I2C mux
      if past_soft_limit(j, pos, cmd[j]): cmd[j] = 0
      pwm_us = 1500 + 500 * cmd[j] // 1000-2000 us
      write_pwm(PWM_PIN[j], pwm_us)
```

`past_soft_limit` must be pose-dependent, not just per joint: the viewer shows combinations (full telescope straight at the window, wide yaw with the arm level) that stay inside every joint limit but leave the box.

## Bill of materials and cost

The priced REV drive hardware totals $1,721.50, leaving about $3,280 under the $5,000 target for structure, cables and custom parts.

| Item | Part | Qty | Unit (USD) | Extended (USD) |
| --- | --- | --- | --- | --- |
| NEO 2.0 Brushless Motor | REV-21-1653 | 6 | 55.00 | 330.00 |
| SPARK MAX Motor Controller | REV-11-2158 | 6 | 100.00 | 600.00 |
| MAXPlanetary System Kit | Base kit | 6 | 36.00 | 216.00 |
| MAXPlanetary NEO 2.0 Input Kit | REV-21-2147 | 6 | 15.25 | 91.50 |
| MAXPlanetary 5:1 Cartridge | REV-21-2103 | 4 | 32.00 | 128.00 |
| MAXPlanetary 4:1 Cartridge | REV-21-2102 | 4 | 32.00 | 128.00 |
| MAXPlanetary 3:1 Cartridge | REV-21-2101 | 4 | 32.00 | 128.00 |
| MAXPlanetary 1:1 Brake Cartridge | REV-21-2131 | 1 | 100.00 | 100.00 |
| **Priced subtotal** |  |  |  | **1,721.50** |

Not yet priced: machined drums and pulleys, cable and sheath hardware, the sealed wall plate, arm tubing, bearings and fasteners, and the power and E-stop parts (designed in the electrical package, not yet priced). Prices are from revrobotics.com as of December 2026.

## Pivot log

The project changed direction four times, each time toward a smaller, more buildable scope.

| Pivot | From | To | Why |
| --- | --- | --- | --- |
| 4 | Arm inside the box | Drives outside, cables through the wall | Glovebox practice keeps drives outside containment; it also makes the motors serviceable |
| 3 | Two missions at once | Glovebox first, rescue robot in Phase 2 | One mission fits the timeline; the arm and motor pack carry over |
| 2 | Physical build | Digital prototype (CAD, simulation, BOM) | No hardware access and a short timeline; reviewers asked for a digital deliverable |
| 1 | VR/AR responder training | Robotics | The conference showed VR training needs Unity or Unreal; robotics fits a CAD and engineering toolkit |

## Lessons learned

- **Check reach before detailing parts.** The first arm went through the front window of a 24 in deep box. Catching it in a quick pose check cost minutes, not a redesign.
- **Run the numbers before picking gear ratios.** The shoulder looked fine at 20:1 until the budget showed 82% of the motor’s continuous torque. A ratio change and a brake fixed it on paper.
- **A constraint can be a feature.** Keeping the drives outside the box first looked like a complication. It ended up removing most of the radiation and contamination concerns from the electronics and made the in-box arm disposable.
- **Mesh CAD is for layout, not analysis.** Fast parametric mesh models were enough for reach, routing and the BOM. FEA and joint-driven motion needed native solids, so the final model was rebuilt in Fusion.
- **Debug the model before trusting the solver.** The first FEA runs failed because the glovebox wall touched the floor along one edge and a fixed constraint was duplicated. Isolating the arm and regenerating contacts fixed both.
- **Sweep the workspace, not just test poses.** Every Fusion test pose was clear, but sliding the joints in the browser viewer found combinations that reach the window or a side wall. That moved the soft limits into the controller design.
- **Scope down early.** Each pivot cut scope, and each cut made the next step possible within the internship timeline.

## Technology stack

| Layer | Tool | Used for |
| --- | --- | --- |
| Concept geometry | Python 3 + numpy (custom parametric mesh scripts) | Arm, cable drive and motor pack as STL files from one parameter set |
| Preview renders | Small C z-buffer renderer | Pose study and assembly images for the slides |
| Analysis | Python | Part masses from CAD volumes, torque budget, BOM totals |
| Viewing / assembly | Onshape (browser) and Fusion 360 | Importing the STLs; Fusion joints for the motion simulation |
| Motion and FEA | Fusion 360 Motion Study and Simulation (static stress) | Joint-driven motion with interference checks; FEA at max payload |
| Hardware | REV Robotics FRC parts | NEO 2.0, SPARK MAX, MAXPlanetary |
| Native CAD | Fusion 360 API (Python script) | Native solids, materials and five as-built joints from one spec file |
| Electronics design | Python-generated SVG drawings | 4-sheet wiring and power schematic, wire list, parts list |
| Control concept | Python on a laptop + ESP32 (Arduino C++) | Xbox controller teleoperation (pseudocode) |
| Browser viewer | Plain WebGL in one HTML file | Kinematics and reach viewer with joint sliders |

## README

### Repository layout

| Path | What it is |
| --- | --- |
| `index.html` | Browser kinematics and reach viewer (no install, works offline) |
| `docs/DESIGN.md` | This document |
| `docs/img/` | CAD renders, FEA plots and electrical sheets used here |
| `docs/electrical/` | 4-sheet schematic (PDF), wire list and electrical parts list (CSV) |
| `src/fusion/` | Fusion 360 API script that builds the native model with joints; `GUIDE.md` walks through motion and FEA |
| `src/concept-cad/` | Original parametric mesh scripts (concept model, torque budget, BOM) |

### Coordinates

Units are millimeters and Z is up. The glovebox floor is z = 0, the arm reaches toward −Y (the glove ports), and the back wall's inner face is at y = +200. The arm base is at y = +80 and the shoulder axis at z = 320.

### Use the viewer

Open `index.html` in any modern browser, or the GitHub Pages link. Drag the sliders to move J1–J5 and the gripper; drag the view to orbit and scroll to zoom. It is a kinematics and reach mock-up only: no physics, dynamics, cable or FEA solver.

### Rebuild the native model in Fusion 360

1. In Fusion, open Utilities > Add-Ins > Scripts and Add-Ins, click the green +, and pick the `src/fusion/GloveboxArm/` folder (Fusion needs the folder name to match the script name).
2. Run `GloveboxArm`. It builds every part as a native solid with materials, grounds the base and the glovebox reference, and adds the five joints below with limits.
3. Follow `src/fusion/GloveboxArm/GUIDE.md` for the motion study and the static stress study.

| Joint | Moves | Type | Axis through (mm) | Limits (Fusion sign) |
| --- | --- | --- | --- | --- |
| J1 | LINK1 yaw column | Revolute about Z | (0, 80, 0) | ±120° |
| J2 | LINK2 outer stage | Revolute about X | (0, 80, 320) | −60° to +40° (+ = down) |
| J3 | LINK3 inner stage | Slider along Y | arm centerline | 0 to −200 mm |
| J4 | LINK4 wrist | Revolute about X | (0, −250, 320) | ±90° |
| J5 | LINK5 roll + gripper | Revolute about Y | (0, −310, 320) | ±180° |

The viewer uses the friendlier sign (+ = up) for J2 and J4 and shows J3 as 0–200 mm of extension.

### Regenerate the concept mesh model

All concept dimensions live in the `P` dictionary at the top of `src/concept-cad/arm.py`:

```bash
cd src/concept-cad
gcc -O3 -o zr zr.c -lm
python3 stage1.py && python3 stage2.py && python3 stage3.py && python3 budget.py && python3 fusion_kit.py
```

## Project plan and results

Every step of the approved plan is complete.

1. **Rebuild the parts as native Fusion solids.** Use the concept STLs as the layout guide so FEA and joint snapping work on real geometry.
2. **Joint the assembly.** Five joints (J1 to J5) with the limits in the README, grounded on the glovebox.
3. **Motion study.** Script a reach sweep and a floor pick; check interference at each extreme pose.
4. **Static stress FEA.** Arm horizontal and fully extended with 1 kg at the gripper; report stress, deflection and safety factor.
5. **Torque budget update.** Replace assumed masses with the native model’s mass properties and re-check every joint.
6. **Electronics schematic.** Power distribution, six SPARK MAX controllers, brake and hardwired E-stop.
7. **Deliverables.** Recorded demonstration video, updated design document, source files and shared Fusion design.

| Check | Pass criterion | Result |
| --- | --- | --- |
| Reach | Gripper reaches the floor near the front wall and both glove-port zones | Pass |
| Interference | No collisions with the glovebox or the arm itself at any joint limit | Pass at every Fusion test pose; some combined extremes need controller soft limits |
| Stress | Minimum safety factor ≥ 2 at max payload | Pass: about 57 |
| Deflection | Gripper sag at full reach small enough for millimeter-level handling (limit to set with the reviewer) | 0.27 mm against an assumed 1 mm budget |
| Torque | Every joint at or under 100% of the 0.5 N·m motor budget | Pass: highest is the shoulder at 67% |
| Cost | Full BOM under $5,000 | $1,721.50 priced; custom parts not yet priced |

## Known limitations and open items

- **Simplified native model.** Tubes, plates and pulleys are modeled; fasteners, bearings and end stops are not.
- **Workspace soft limits.** Joint limits alone let the arm reach the window or a side wall at some combined poses; the controller's pose-dependent soft limits are designed but not yet written.
- **Control is a concept.** The teleoperation code is pseudocode; nothing has run on hardware.
- **Approximate gearbox and motor geometry.** The MAXPlanetary and NEO models are stand-ins built to published outer dimensions; swap in REV’s models.
- **Cable coupling.** Cables crossing the shoulder and telescope change length slightly as those joints move. The sheaths absorb most of it; the motion study should quantify the rest.
- **Not modeled yet:** telescope bearings and end stops, cable tensioners, fasteners, and the wall plate’s gasket and seal details.
- **Assumed loads.** Cable efficiency, slide friction and bearing friction are estimates until a test or a supplier figure replaces them.
- **Facility specifics.** Glovebox size, port layout and wall-penetration rules are assumed; a real site would set them.

## References

- [Human and Robotic Testing in Gloveboxes to Reduce Worker Fatigue (OSTI 23005401)](https://www.osti.gov/biblio/23005401): repetitive-strain injury rates in glovebox work; FIU UR5 glovebox tests
- [Robot inside a glovebox for lathe operations, UT Austin with LANL (OSTI 975624)](https://www.osti.gov/biblio/975624)
- [Radiation levels inside Fukushima too high for robot (CBC, 2017)](https://www.cbc.ca/amp/1.3973908)
- [MT200 master-slave telemanipulator, Getinge La Calène and CEA (NS Energy)](https://www.nsenergybusiness.com/?p=168708)
- [Universal Robots price guide (Standard Bots)](https://standardbots.com/articles/universal-robot-price)
- [SO-101 low-cost robot arm (Hackster)](https://www.hackster.io/news/hugging-face-launches-the-so-101-an-upgraded-low-cost-3d-printable-autonomous-robot-arm-532360f441eb)
- [REV NEO Brushless Motor V1.1 page (dimensions, NEO 2.0 successor)](https://www.revrobotics.com/rev-21-1650/)
- [REV SPARK MAX Motor Controller](https://revrobotics.com/rev-11-2158)
- [REV MAXPlanetary System](https://revrobotics.com/rev-21-2100)
- [Y-12 and UT National Security Prototype Center](https://www.y12.doe.gov/node/14426)
