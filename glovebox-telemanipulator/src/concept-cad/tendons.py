"""Stage 2: pull-pull cable drive. Every joint gets a capstan pulley and two cables in sheaths
(Bowden style), so the sheaths can flex across moving joints. All sheaths end at a sealed
bulkhead in the back wall; nothing powered is inside the box."""
from arm import *

SHEATH_R, CABLE_R = 2.5, 0.8          # 5 mm OD housing, ~1.6 mm cable (ASSUMPTION)


def pt(F, p):
    return (F @ np.r_[p, 1.0])[:3]


def bulkhead_ports():
    """11 ferrule positions on the back wall (world), two rows."""
    by = P['back_wall_y']
    xs = np.linspace(-75, 75, 6)
    ports = [(x, by, 190) for x in xs] + [(x, by, 150) for x in xs[:5] + 15]
    return [np.array(p, float) for p in ports]


def tendon_parts(pose):
    p = P; F = frames(**pose); parts = {}
    yawF, shF, tipF, wrF, rollF = F['yaw'], F['shoulder'], F['tip'], F['wrist'], F['roll']
    tip_y = F['tip_y']; inner_rear = tip_y + p['inner_len']
    pulleys, cables, stops, sheaths = [], [], [], []
    ports = bulkhead_ports(); port_i = iter(range(len(ports)))

    def route(local_pts, frame_list, label):
        """Sheath from a stop through waypoints, then bundled down the back of the column to the bulkhead."""
        world = [pt(Fr, q) for q, Fr in zip(local_pts, frame_list)]
        i = next(port_i); off = (i - 6) * 6.5
        path = world + [pt(yawF, (off, 36, 250)), pt(yawF, (off, 36, 110)), pt(yawF, (off, 55, 80)),
                        ports[i] + (0, -45, -20), ports[i] + (0, 14, 0)]
        sheaths.append(polyline_tube(path, SHEATH_R, 10))

    # ---- J1 yaw: turntable rim is the capstan (r=75). Cables leave tangentially toward the wall.
    baseF = F['base']
    for sx in (-1, 1):
        a, b = pt(baseF, (sx * 76, 0, 56)), pt(baseF, (sx * 76, 95, 56))
        cables.append(cyl_between(a, b, CABLE_R, 8))
        stops.append(box(14, 10, 14, sx * 76, 100, 56).T(baseF))
    # J1 sheaths (fixed, short): stop -> bulkhead
    for sx in (-1, 1):
        i = next(port_i); s0 = pt(baseF, (sx * 76, 105, 56))
        sheaths.append(polyline_tube([s0, s0 + (0, 25, 40), ports[i] + (0, -40, -10), ports[i] + (0, 14, 0)], SHEATH_R, 10))
    parts['J1_cable_guide_groove'] = (ring(77, 74, 4, 64, 54).T(yawF), C['cable'])

    # ---- J2 shoulder: r=45 capstan on the axle, outside the right clevis plate (rotates with arm)
    parts['J2_capstan_pulley_r45'] = (pulley(45, 10, 2.5, 6).T(chain(shF, tr(48, 0, 0), ry(90))), C['blue'])
    for sy in (-1, 1):
        a, b = pt(yawF, (48, sy * 46, 320)), pt(yawF, (48, sy * 46, 245))
        cables.append(cyl_between(a, b, CABLE_R, 8))
        stops.append(box(10, 12, 10, 48, sy * 46, 240).T(yawF))
        route([(48, sy * 46, 235), (40, 36, 255)], [yawF] * 2, f'J2{sy}')

    # ---- J3 telescope: cable loop on the outer stage, anchored to the inner stage rear
    side = 27
    front_idler_y = -p['outer_len'] + 18
    tail_y = p['tail'] - 18
    parts['J3_idler_pulleys_x2'] = (merge([pulley(10, 8, 1.5, 3).T(chain(shF, tr(side + 6, yy, 0), ry(90))) for yy in (front_idler_y, tail_y)]), C['blue'])
    anchor = (side + 6, inner_rear, 10)
    parts['J3_cable_anchor_block'] = (box(10, 14, 14, side, inner_rear, 6).T(shF), C['blue'])
    # cable A: anchor -> front idler -> back along bottom -> tail stop (pull = extend)
    A = [anchor, (side + 6, front_idler_y, 10), (side + 6, front_idler_y, -10), (side + 6, tail_y - 25, -10)]
    # cable B: anchor -> tail stop directly (pull = retract)
    B = [anchor, (side + 6, tail_y, 10)]
    for path in (A, B):
        cables.append(polyline_tube([pt(shF, q) for q in path], CABLE_R, 8))
    stops.append(box(10, 8, 30, side + 6, tail_y + 8, 0).T(shF))
    for zz in (10, -10):
        route([(side + 6, tail_y + 14, zz), (20, p['tail'] + 10, 30), (0, 10, 0)], [shF, shF, yawF @ tr(0, 0, 320)], 'J3')

    # ---- J4 wrist pitch: r=17 capstan on the wrist axle (rotates with wrist)
    parts['J4_capstan_pulley_r17'] = (pulley(17, 6, 1.5, 3).T(chain(wrF, tr(29, 0, 0), ry(90))), C['blue'])
    for sz in (-1, 1):
        a, b = pt(wrF, (29, 0, sz * 18)), pt(tipF, (29, 45, sz * 18))
        cables.append(cyl_between(a, b, CABLE_R, 8))
        stops.append(box(8, 8, 8, 29, 50, sz * 18).T(tipF))
        route([(29, 56, sz * 18), (18, inner_rear, 26), (12, p['tail'], 30), (0, 12, 0)],
              [tipF, shF, shF, yawF @ tr(0, 0, 320)], 'J4')

    # ---- J5 wrist roll: the roll flange (r=28) is the capstan
    parts['J5_capstan_groove'] = (ring(29.5, 26.5, 3, 48, -1.5).T(chain(rollF, tr(0, -4, 0), rx(90))), C['blue'])
    for sx in (-1, 1):
        a, b = pt(rollF, (sx * 29, -4, 0)), pt(wrF, (sx * 29, -22, 0))
        cables.append(cyl_between(a, b, CABLE_R, 8))
        stops.append(box(8, 8, 8, sx * 29, -18, 0).T(wrF))
        route([(sx * 29, -12, 0), (sx * 10, 0, 26), (16, 60, 26), (14, inner_rear, 26), (10, p['tail'], 30), (0, 12, 0)],
              [wrF, tipF, tipF, shF, shF, yawF @ tr(0, 0, 320)], 'J5')

    # ---- Gripper: one closing cable down the hollow roll axis + return spring in the palm
    parts['gripper_return_spring'] = (ring(7, 5.5, 14, 16, 0).T(chain(rollF, tr(0, -8, 0), rx(90))), C['steel'])
    cables.append(cyl_between(pt(rollF, (0, -18, 0)), pt(wrF, (0, -20, 0)), CABLE_R, 8))
    stops.append(box(8, 8, 8, 0, -14, 22).T(wrF))
    route([(0, -14, 28), (0, 0, 30), (8, 60, 30), (8, inner_rear, 30), (6, p['tail'], 32), (0, 14, 0)],
          [wrF, tipF, tipF, shF, shF, yawF @ tr(0, 0, 320)], 'grip')

    # ---- sealed bulkhead in the back wall (ASSUMPTION: bolted, gasketed plate)
    by, t = p['back_wall_y'], p['wall_t']
    plate = box(220, 6, 110, 0, by - 3, 170)
    ferrules = merge([ring(5, 2.6, t + 20, 16, -6).T(chain(tr(*q), rx(-90))) for q in ports])
    parts['wall_bulkhead_plate'] = (plate, C['dark'])
    parts['wall_bulkhead_ferrules_x11'] = (ferrules, C['steel'])
    parts['cables_inside'] = (merge(cables), C['cable'])
    parts['cable_stops'] = (merge(stops), C['dark'])
    parts['sheaths_inside_box'] = (merge(sheaths), C['sheath'])
    return parts
