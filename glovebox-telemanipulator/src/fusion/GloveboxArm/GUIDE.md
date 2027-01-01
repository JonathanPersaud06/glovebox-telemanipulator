# Glovebox Arm in Fusion 360: build, animate, FEA

Due January 8. Plan on about an hour for Parts 1 to 3 and an hour for Part 5.

## Part 0: Before you start

1. **Check your license.** You need the free Education license, not "Personal Use". The Personal Use license restricts simulation, so the FEA steps won't work on it.
2. **Copy the `src/fusion/GloveboxArm` folder from this repo** somewhere permanent, such as `Documents\FusionScripts\GloveboxArm`. Keep all three files together:
   - `GloveboxArm.py`
   - `arm_spec.py`
   - `GloveboxArm.manifest`

## Part 1: Run the script (5 minutes)

1. Open Fusion. Go to the **Utilities** tab, choose **Add-Ins**, then **Scripts and Add-Ins**. The shortcut is Shift+S.
2. Click the **+** next to "My Scripts", choose **Script or add-in from device**, and pick the `GloveboxArm` folder.
3. Select **GloveboxArm** and click **Run**.
4. A new design opens with the glovebox and arm. A message box then says either "built: 7 components, 5 joints" or lists anything to fix.
5. **File > Save**, and name it "Glovebox Arm".

If you get an error, screenshot the message box and send it to me.

## Part 2: Check the joints

In the browser panel on the left you should see:
- **7 components:** `GLOVEBOX_reference` and `LINK0` to `LINK5`.
- **A Joints folder** with `J1` to `J5`.

Then test them:
- **Drag the gripper.** The whole arm should follow, and each joint should stop at its limit.
- **Set an exact value:** right-click a joint, choose **Drive Joints**, and type the value.
- **Reset after dragging:** Assemble tab > Position > **Revert**.

| Joint | Moves | Limits | Sign |
|---|---|---|---|
| J1 | Base yaw | −120° to +120° | |
| J2 | Shoulder pitch | −60° to +40° | + = arm down |
| J3 | Telescope | −200 to 0 mm | − = extend |
| J4 | Wrist pitch | −90° to +90° | |
| J5 | Wrist roll | −180° to +180° | |

If a joint turns the opposite way from this table, right-click it, choose **Edit Joint**, and click **Flip**.

## Part 3: Animations (Motion Study)

1. Go to the **Assemble** tab and choose **Motion Study**.
2. Click the five joints in the browser so each gets a line on the graph.
3. The graph runs from step 0 to 100. Click a joint's line at a step to add a keyframe, then type the value. Angles are in degrees, J3 is in mm.
4. Press **Play**.
5. To record, start a screen recording first: **Win+Alt+R** (Xbox Game Bar) or OBS.

### Clip A: Reach sweep

Shows the working area.

| Step | J1 | J2 | J3 | J4 | J5 |
|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 | 0 |
| 20 | −90 | 0 | 0 | 0 | 0 |
| 40 | 90 | 0 | 0 | 0 | 0 |
| 55 | 0 | −45 | 0 | 0 | 0 |
| 75 | 0 | 0 | −200 | 0 | 0 |
| 100 | 0 | 0 | 0 | 0 | 0 |

### Clip B: Floor pick

The final pose is checked: no collisions and clear of the floor.

| Step | J1 | J2 | J3 | J4 | J5 |
|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 | 0 |
| 25 | 25 | 0 | 0 | 0 | 0 |
| 50 | 25 | 20 | −200 | 0 | 0 |
| 70 | 25 | 20 | −200 | 40 | 90 |
| 85 | 25 | 20 | −200 | 40 | 90 |
| 100 | 0 | 0 | 0 | 0 | 0 |

For clean video:
- Set the visual style to "Shaded with visible edges only".
- Hide `GLOVEBOX_reference`'s back wall if it blocks the view.
- Keep the camera still while recording.

## Part 4: Interference check

This goes on the Motion Study slide.

1. **Show a pose that passes.** Use Drive Joints to set J1 25, J2 20, J3 −200, J4 40, J5 0. Go to **Inspect > Interference**, select all the components, and click **Compute**. You should get no interference. Screenshot it.
2. **Show a pose that fails** (optional, but it makes a good slide). Set J2 30, J3 −200, J4 55. The gripper hits the floor. That's why the controller needs limits that depend on the pose, not just per-joint limits.

## Part 5: FEA (static stress)

1. **Set the worst-case pose:** J1 0, J2 0, J3 −200, J4 0, J5 0, then save. That's the arm horizontal and fully extended.
2. Switch to the Simulation workspace: **Workspace dropdown > Simulation**. Choose **New Simulation Study > Static Stress > Create Study**.
3. **Remove the glovebox from the study.** In the study browser, open Model Components, right-click `GLOVEBOX_reference`, and choose **Exclude from Simulation**.
4. **Materials:** open **Study Materials** and check they say "Same as model". The script assigned Aluminum 6061 and Steel.
5. **Constraint:** choose **Constraints > Fixed** and click the **bottom face of the base plate** (LINK0).
6. **Payload:** choose **Loads > Force**, click the **front face of the palm** (the disc the fingers stick out of), and enter **9.81 N in −Z**. Use the vector option with Fz = −9.81. That's the 1 kg payload.
7. **Gravity:** choose **Loads > Gravity**, turn it on, and point it in −Z. This adds the weight of the arm itself.
8. **Contacts:** choose **Contacts > Automatic Contacts** and generate. These bond the faces where links touch: hub to clevis, inner tube to outer tube, wrist to clevis, roll flange to wrist, turntable to housing. Bonded is right here, since the joints hold still in a static pose.
9. **Mesh:** choose **Mesh > Generate Mesh**, using the defaults.
10. **Solve:** run **Pre-check** and wait for a green check, then **Solve**. Running it locally is fine; the model is small.
11. **Results:** record three numbers and screenshot each plot:
    - minimum **Safety Factor**
    - maximum **Stress** (von Mises, MPa)
    - maximum **Displacement** (mm, expected at the gripper)

**Sanity check.** The shoulder sees about 12.4 N·m. A 40 × 40 × 3 mm aluminum tube has a section modulus of about 5,100 mm³, so the tube's bending stress is roughly 2.4 MPa. Aluminum 6061-T6 yields around 275 MPa, so expect a very high safety factor. Fusion caps the plot at 15.

The highest stress will probably be where the hub meets the clevis plates. If you see huge stress or the solver says the model is unconstrained, a contact is missing: redo step 8.

## Part 6: What goes on the slides

| Slide | Content |
|---|---|
| CAD Assembly Overview | Screenshot of the native model, plus one with joints visible |
| Motion Study | Clip A and Clip B videos, plus the interference screenshot |
| FEA | Safety factor plot and displacement plot; min SF, max stress, max sag |
| Torque Budget | Replace "2.8 kg moving mass" with the real total: Inspect > Properties on LINK1 to LINK5 |

## Troubleshooting

- **The script doesn't appear in the list.** The folder needs `GloveboxArm.py` and `GloveboxArm.manifest` with matching names.
- **"Material not found".** Right-click the body, choose **Physical Material**, and drag Aluminum 6061 onto it.
- **"Joint … failed".** Make it by hand: go to **Assemble > As-built Joint**, pick the two components, type, axis, and pivot point from `arm_spec.py`'s `JOINTS` list (in mm).
- **Simulation is greyed out or asks for an extension.** You're on the Personal Use license. Switch to Education.
