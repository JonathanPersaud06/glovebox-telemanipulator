"""Stage 3: drive pack OUTSIDE the back wall. One module per cable pair:
NEO motor -> MAXPlanetary gearbox -> capstan drum (pull-pull, cables wrap top and bottom).
Motor stand-in uses REV's published NEO dims: 60 mm dia, 58.25 mm body, 8 mm x 35 mm keyed shaft.
Swap in REV's real NEO model in Onshape (public document) at the same origin.
MAXPlanetary stand-in is APPROXIMATE (square body ~57 mm, 25.4 mm per stage)."""
from tendons import *

# joint -> (bulkhead ports, drum radius mm, gearbox stages) - ratios come from the torque budget
MODULES = [
    ('J1_yaw',        (0, 1), 15, (5, 5)),
    ('J2_shoulder',   (2, 3), 15, (5, 5)),
    ('J3_telescope',  (4, 5), 15, (4, 3)),
    ('J4_wrist_pitch', (6, 7), 10, (4, 3)),
    ('J5_wrist_roll', (8, 9), 12, (4, 3)),
    ('gripper',       (10,), 10, (4, 3)),
]
NEO_R, NEO_L, SHAFT_R, SHAFT_L = 30.0, 58.25, 4.0, 35.0
GB_W, GB_STAGE, GB_BASE = 57.0, 25.4, 20.0


def module_origin(k):
    """Drum center for module k (world). Two rows of three behind the wall."""
    col, row = k % 3, k // 3
    return np.array([-250 + col * 250, 300.0, 150.0 + row * 170])


def drive_parts():
    p = P; parts = {}
    motors, boxes, drums, brackets, cables, sheaths, frame = [], [], [], [], [], [], []
    ports = bulkhead_ports()
    wall_out = p['back_wall_y'] + p['wall_t']
    for k, (name, pidx, r_drum, stages) in enumerate(MODULES):
        o = module_origin(k)
        M = tr(*o)          # module frame: shaft axis along +x, drum at origin
        drums.append(pulley(r_drum, 22, 2.5, 6.4).T(M @ ry(90)))
        gb_len = GB_BASE + GB_STAGE * len(stages)
        x0 = 20.0
        boxes.append(box(gb_len, GB_W, GB_W, x0 + gb_len / 2, 0, 0).T(M))
        xm = x0 + gb_len
        motors.append((cyl(NEO_R, NEO_L, 48) + cyl(12, 4, 24, NEO_L)).T(M @ tr(xm, 0, 0) @ ry(90)))
        brackets.append(box(6, 90, 110, x0 - 3, 0, -10).T(M))            # gearbox face plate
        brackets.append(box(60, 90, 6, x0 + 25, 0, -63).T(M))            # foot to shelf
        # cable stops on a small bracket between drum and wall, cables leave drum top/bottom toward wall
        zs = (r_drum + 2.5, -(r_drum + 2.5)) if len(pidx) == 2 else (r_drum + 2.5,)
        for zz, pi in zip(zs, pidx):
            stop_y = o[1] - 45
            a = o + (0, 0, zz); b = np.array([o[0], stop_y, o[2] + zz])
            cables.append(cyl_between(a, b, CABLE_R, 8))
            brackets.append(box(14, 8, 12, o[0], stop_y - 4, o[2] + zz))
            port_out = ports[pi] + (0, p['wall_t'] + 14, 0)
            path = [port_out, port_out + (0, 22, 0), b + (0, -30, 0), b + (0, -8, 0)]
            sheaths.append(polyline_tube(path, SHEATH_R, 10))
    # shelves + side posts (aluminum)
    for z in (150 - 75, 320 - 75):
        frame.append(box(820, 200, 8, 0, 330, z - 4))
    for sx in (-1, 1):
        frame.append(box(30, 30, 400, sx * 410, 410, 200))
        frame.append(box(30, 30, 400, sx * 410, wall_out + 15, 200))
    parts['drive_NEO_motor_standins_x6'] = (merge(motors), C['motor'])
    parts['drive_MAXPlanetary_standins_x6'] = (merge(boxes), C['alu'])
    parts['drive_capstan_drums_x6'] = (merge(drums), C['blue'])
    parts['drive_brackets_and_cable_stops'] = (merge(brackets), C['dark'])
    parts['drive_frame_shelves'] = (merge(frame), C['steel'])
    parts['cables_outside'] = (merge(cables), C['cable'])
    parts['sheaths_outside_box'] = (merge(sheaths), C['sheath'])
    return parts
