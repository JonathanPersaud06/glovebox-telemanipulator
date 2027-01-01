"""Glovebox telemanipulator - parametric concept model.
Stage 1: bare 5-DOF arm + 3-claw gripper.  Stage 2: cables/pulleys.  Stage 3: outside drive pack.
World frame: z up, floor at z=0, arm reaches toward -y (front wall / glove ports), back wall at y=+200.
All dimensions in mm. Every value marked ASSUMPTION is a placeholder until glovebox research sets it.
"""
import numpy as np
from meshlib import *

# ---------------- parameters ----------------
P = dict(
    # glovebox reference envelope (ASSUMPTION: typical small lab glovebox, ~36 W x 30 D x 30 H in interior)
    box_w=900, box_front_y=-560, back_wall_y=200, box_h=750, wall_t=12,
    port_r=101.5, port_x=250, port_z=380,          # 8 in glove ports (ASSUMPTION)
    # arm
    base_y=80, shoulder_z=320,
    outer_w=40, outer_t=3, outer_len=280, tail=70,  # fixed telescope stage
    inner_w=32, inner_t=2.5, inner_len=290, ext_max=200,
    wrist_len=60, palm_r=36, finger_len=(55, 40),
)

C = dict(steel='9AA3AE', alu='C9D1DA', dark='2B2F36', orange='EA580C', glass='7DD3FC',
         cable='111827', sheath='F59E0B', motor='3F4650', blue='2563EB')


def frames(yaw=0, pitch=10, ext=100, wpitch=0, roll=0):
    p = P
    Fb = tr(0, p['base_y'], 0)
    F1 = Fb @ rz(yaw)
    F2 = F1 @ tr(0, 0, p['shoulder_z']) @ rx(-pitch)
    tip = -(p['outer_len'] + 30 + ext)
    F3 = F2 @ tr(0, tip, 0)                       # telescope tip
    F4 = F3 @ rx(-wpitch)                         # wrist pitch
    F5 = F4 @ tr(0, -p['wrist_len'], 0) @ ry(roll)  # wrist roll
    return dict(base=Fb, yaw=F1, shoulder=F2, tip=F3, wrist=F4, roll=F5, tip_y=tip)


def glovebox():
    p = P
    w, fy, by, h, t = p['box_w'], p['box_front_y'], p['back_wall_y'], p['box_h'], p['wall_t']
    floor = box(w, by - fy, t, 0, (by + fy) / 2, -t / 2)
    back = box(w, t, h, 0, by + t / 2, h / 2)
    ports = merge([ring(p['port_r'] + 14, p['port_r'], 20, 64).T(chain(tr(sx, fy, p['port_z']), rx(90)))
                   for sx in (-p['port_x'], p['port_x'])])
    frame = merge([box(w, t, 20, 0, fy - t / 2, 10), box(w, t, 20, 0, fy - t / 2, h - 10),
                   box(20, t, h, -w / 2 + 10, fy - t / 2, h / 2), box(20, t, h, w / 2 - 10, fy - t / 2, h / 2)])
    return {'glovebox_floor': (floor, C['steel']), 'glovebox_back_wall': (back, C['steel']),
            'glovebox_front_frame_and_ports': (frame + ports, C['dark'])}


def arm_parts(pose):
    p = P; F = frames(**pose); parts = {}
    # --- fixed base (bolts to floor)
    parts['base_plate'] = (merge([box(220, 220, 10, 0, 0, 5)] +
                                 [cyl(6, 3, 16, 10).T(tr(sx * 90, sy * 90, 0)) for sx in (-1, 1) for sy in (-1, 1)]).T(F['base']), C['dark'])
    parts['yaw_bearing_housing'] = (ring(62, 30, 40, 64, 10).T(F['base']), C['alu'])
    # --- J1 yaw stage
    turntable = ring(75, 20, 12, 64, 50)
    column = merge([box(56, 56, 6, 0, 0, 65), sqtube(50, 4, 222, 0).T(chain(tr(0, 0, 68), rx(-90), tr(0, 0, 0)))])
    clevis = merge([box(8, 90, 90, sx * 34, 0, p['shoulder_z']) for sx in (-1, 1)] + [box(76, 50, 8, 0, 0, 286)])
    parts['J1_turntable'] = (turntable.T(F['yaw']), C['orange'])
    parts['J1_column_and_shoulder_clevis'] = ((column + clevis).T(F['yaw']), C['alu'])
    # --- J2 shoulder + fixed outer stage
    hub = cyl(24, 60, 48, -30).T(ry(90))
    axle = cyl(6, 96, 24, -48).T(ry(90))
    outer = sqtube(p['outer_w'], p['outer_t'], p['outer_len'] + p['tail'], p['tail'])
    collar = box(52, 14, 52, 0, -p['outer_len'] + 7, 0) + box(52, 14, 52, 0, p['tail'] - 7, 0)
    parts['J2_shoulder_hub_and_axle'] = ((hub + axle).T(F['shoulder']), C['orange'])
    parts['J3_outer_stage'] = ((outer + collar).T(F['shoulder']), C['alu'])
    # --- J3 telescope inner stage (moves with ext)
    tip = F['tip_y']
    inner = sqtube(p['inner_w'], p['inner_t'], p['inner_len'], tip + p['inner_len'])
    parts['J3_inner_stage'] = (inner.T(F['shoulder']), C['steel'])
    # --- J4 wrist pitch
    wclev = merge([box(6, 34, 40, sx * 22, -6, 0) for sx in (-1, 1)])
    parts['J4_wrist_clevis'] = (wclev.T(F['tip']), C['alu'])
    wblock = merge([cyl(17, 38, 32, -19).T(ry(90)), box(36, p['wrist_len'] - 20, 36, 0, -(p['wrist_len'] + 20) / 2 + 0, 0)])
    parts['J4_wrist_body'] = (wblock.T(F['wrist']), C['orange'])
    # --- J5 roll + 3-claw gripper
    flange = ring(28, 0, 8, 48, 0).T(rx(90))                  # along -y
    palm = ring(p['palm_r'], 0, 12, 48, 8).T(rx(90))
    fingers = []
    L1, L2 = p['finger_len']
    open_deg = pose.get('grip_open', 12)
    for k in range(3):
        a = k * 120
        prox = box(10, L1, 14, 0, -L1 / 2, 0).T(rx(0))
        dist = box(9, L2, 12, 0, -L2 / 2, 0)
        tipk = box(9, 10, 6, 0, -5, -5)
        f = merge([prox.T(rx(-open_deg)),
                   (dist + tipk.T(tr(0, -L2 + 5, 2))).T(chain(rx(-open_deg), tr(0, -L1, 0), rx(28)))])
        # place finger on palm at radius 26, pointing -y, fingers curl toward axis (-z in local before spin)
        fingers.append(f.T(chain(ry(a), tr(0, -20, 26))))
    parts['J5_roll_flange'] = (flange.T(F['roll']), C['dark'])
    parts['gripper_palm'] = (palm.T(F['roll']), C['dark'])
    parts['gripper_fingers_x3'] = (merge(fingers).T(F['roll']), C['orange'])
    return parts, F
