"""GloveboxArm - Fusion 360 script.
Builds the glovebox telemanipulator as native solid components (one per moving link),
assigns materials, grounds the base, and adds 5 as-built joints with limits.

Run: Utilities > Add-Ins > Scripts and Add-Ins > select GloveboxArm > Run.
It opens a NEW design, so nothing you already have is touched.
Geometry lives in arm_spec.py (millimeters). Fusion's API works in centimeters; this file converts.
"""
import adsk.core
import adsk.fusion
import importlib
import math
import os
import sys
import traceback

HERE = os.path.dirname(os.path.realpath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import arm_spec  # noqa: E402
importlib.reload(arm_spec)

CM = 0.1  # mm -> cm


def pt(p):
    return adsk.core.Point3D.create(p[0] * CM, p[1] * CM, p[2] * CM)


def vec(v):
    out = adsk.core.Vector3D.create(float(v[0]), float(v[1]), float(v[2]))
    out.normalize()
    return out


def make_prim(tbm, prim):
    if prim[0] == 'box':
        _, c, l, w, L, W, H = prim
        obb = adsk.core.OrientedBoundingBox3D.create(pt(c), vec(l), vec(w), L * CM, W * CM, H * CM)
        return tbm.createBox(obb)
    _, p1, p2, r = prim
    return tbm.createCylinderOrCone(pt(p1), r * CM, pt(p2), r * CM)


def build_link_body(tbm, pieces):
    """Each piece: union its 'add' primitives, subtract its 'cut' primitives. Then union all pieces."""
    result = None
    for piece in pieces:
        body = None
        for mode, prim in piece:
            if mode != 'add':
                continue
            b = make_prim(tbm, prim)
            if body is None:
                body = b
            else:
                tbm.booleanOperation(body, b, adsk.fusion.BooleanTypes.UnionBooleanType)
        for mode, prim in piece:
            if mode == 'cut':
                tbm.booleanOperation(body, make_prim(tbm, prim), adsk.fusion.BooleanTypes.DifferenceBooleanType)
        if result is None:
            result = body
        else:
            tbm.booleanOperation(result, body, adsk.fusion.BooleanTypes.UnionBooleanType)
    return result


def find_material(app, name):
    for i in range(app.materialLibraries.count):
        lib = app.materialLibraries.item(i)
        try:
            m = lib.materials.itemByName(name)
        except Exception:
            m = None
        if m:
            return m
    return None


def pivot_point(root, p):
    """A sketch point at p (mm), on a hidden construction plane at that height."""
    planes = root.constructionPlanes
    pin = planes.createInput()
    pin.setByOffset(root.xYConstructionPlane, adsk.core.ValueInput.createByReal(p[2] * CM))
    plane = planes.add(pin)
    sk = root.sketches.add(plane)
    sp = sk.sketchPoints.add(sk.modelToSketchSpace(pt(p)))
    plane.isLightBulbOn = False
    sk.isVisible = False
    return sp


AXIS = {'X': 'XAxisJointDirection', 'Y': 'YAxisJointDirection', 'Z': 'ZAxisJointDirection'}


def run(context):
    app = adsk.core.Application.get()
    ui = app.userInterface
    notes = []
    try:
        doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        design = adsk.fusion.Design.cast(app.activeProduct)
        design.designType = adsk.fusion.DesignTypes.ParametricDesignType
        root = design.rootComponent
        tbm = adsk.fusion.TemporaryBRepManager.get()

        occs = {}
        for name, spec in arm_spec.LINKS.items():
            occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            comp = occ.component
            comp.name = name
            body_t = build_link_body(tbm, spec['pieces'])
            bf = comp.features.baseFeatures.add()
            bf.startEdit()
            comp.bRepBodies.add(body_t, bf)
            bf.finishEdit()
            body = comp.bRepBodies.item(comp.bRepBodies.count - 1)
            body.name = name + '_body'
            mat = find_material(app, spec['material'])
            if mat:
                body.material = mat
            else:
                notes.append('Material "%s" not found for %s: set it by hand.' % (spec['material'], name))
            occs[name] = occ

        occs['GLOVEBOX_reference'].isGrounded = True
        occs['LINK0_base'].isGrounded = True

        for (jname, jtype, child, parent, piv, axis, (lo, hi)) in arm_spec.JOINTS:
            try:
                geom = adsk.fusion.JointGeometry.createByPoint(pivot_point(root, piv))
                inp = root.asBuiltJoints.createInput(occs[child], occs[parent], geom)
                direction = getattr(adsk.fusion.JointDirections, AXIS[axis])
                if jtype == 'revolute':
                    inp.setAsRevoluteJointMotion(direction)
                else:
                    inp.setAsSliderJointMotion(direction)
                j = root.asBuiltJoints.add(inp)
                j.name = jname
                motion = j.jointMotion
                if jtype == 'revolute':
                    lim = motion.rotationLimits
                    lim.isMinimumValueEnabled = True
                    lim.minimumValue = math.radians(lo)
                    lim.isMaximumValueEnabled = True
                    lim.maximumValue = math.radians(hi)
                else:
                    lim = motion.slideLimits
                    lim.isMinimumValueEnabled = True
                    lim.minimumValue = lo * CM
                    lim.isMaximumValueEnabled = True
                    lim.maximumValue = hi * CM
            except Exception:
                notes.append('Joint %s failed: %s' % (jname, traceback.format_exc().splitlines()[-1]))

        app.activeViewport.fit()
        msg = 'GloveboxArm built: 7 components, 5 joints.'
        if notes:
            msg += '\n\nCheck these:\n- ' + '\n- '.join(notes)
        else:
            msg += '\n\nDrag the gripper to test the joints.'
        ui.messageBox(msg)
    except Exception:
        if ui:
            ui.messageBox('GloveboxArm failed:\n{}'.format(traceback.format_exc()))
