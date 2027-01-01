# Glovebox Telemanipulator

A low-cost, cable-driven 5-DOF arm with a 3-claw gripper for glovebox work. Every motor and all electronics sit outside the box; only sheathed cables pass through a sealed wall plate. Built as a digital prototype for a winternship project: Fusion 360 CAD and motion study, static stress FEA, a torque budget, a 4-sheet electrical design, an Xbox-controller teleoperation concept, and a priced BOM.

**[Open the interactive viewer](https://YOUR-USERNAME.github.io/glovebox-telemanipulator/)** · **[Read the design document](docs/DESIGN.md)**

![Native Fusion model in the floor-pick pose](docs/img/cad_native_floor_pick.png)

## Try the arm in your browser

1. Open the viewer link above (or download this repo and double-click `index.html`; nothing to install, works offline).
2. Drag the sliders to move J1–J5 and the gripper, or press a pose button or **Play pose tour**.
3. Drag the view to orbit and scroll to zoom. The panel shows the gripper tip position and whether the arm is still inside the glovebox.

> **Kinematics and reach mock-up only.** The viewer moves the real Fusion dimensions through the real joint limits. It does not simulate physics, dynamics, cable behavior or stress; those results come from the Fusion studies in the design document.

## Results at a glance

| Check | Result |
| --- | --- |
| Static stress (1 kg at full extension) | Peak 4.83 MPa, minimum safety factor ≈ 57 |
| Gripper deflection | 0.27 mm (1 mm budget, assumed) |
| Torque budget | Every joint under its motor budget; shoulder highest at 67% |
| Safety | Hardwired latching E-stop cuts drive power; software cannot override it |
| Priced drive hardware | $1,721.50 of a $5,000 target |

## What's in this repository

| Path | Contents |
| --- | --- |
| `index.html` | Browser kinematics and reach viewer (single file, plain WebGL) |
| `docs/DESIGN.md` | Full design document: approach, analysis, FEA, electronics, controls, BOM, lessons learned |
| `docs/electrical/` | 4-sheet schematic (PDF), wire list and electrical parts list |
| `docs/img/` | CAD renders, FEA plots and schematic sheets |
| `src/fusion/` | Fusion 360 API script that builds the native model with joints, plus a step-by-step guide |
| `src/concept-cad/` | Original parametric concept-model scripts, torque budget and BOM |

## Publish with GitHub Pages

Settings → Pages → Source: **Deploy from a branch** → Branch: `main`, folder `/ (root)` → Save. The viewer appears at `https://YOUR-USERNAME.github.io/glovebox-telemanipulator/` within a minute or two. Replace `YOUR-USERNAME` in the link at the top of this file.
