"""Geometry of the native Fusion model, as plain data (millimeters, Z up, arm reaches toward -Y).
Shared by the Fusion script and the offline interference check.

Each link = list of PIECES; a piece = list of (mode, primitive), mode 'add' or 'cut'.
A piece is built from its 'add' primitives, then its 'cut' primitives are subtracted; pieces are then unioned.
Primitives:
  ('box', center, length_dir, width_dir, L, W, H)   H runs along cross(length_dir, width_dir)
  ('cyl', p1, p2, r)
"""
import math

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
BASE_Y, SH_Z = 80.0, 320.0          # arm base center y, shoulder height
J4_Y, J5_Y = -250.0, -310.0         # wrist pitch and wrist roll pivot y (zero pose)


def finger(a_deg):
    a = math.radians(a_deg)
    u = (math.sin(a), 0.0, math.cos(a))          # radial direction
    t = (math.cos(a), 0.0, -math.sin(a))         # tangential direction
    c = lambda y, r: (r * u[0], y, SH_Z + r * u[2])
    return [('add', ('box', c(-357.5, 26), Y, t, 55, 10, 14)),   # finger, y -385..-330
            ('add', ('box', c(-380.0, 14), Y, t, 10, 9, 12))]     # inward fingertip


LINKS = {
    # reference only, grounded; hide or remove it for FEA
    'GLOVEBOX_reference': dict(material='Steel', pieces=[
        [('add', ('box', (0, -174, -6), X, Y, 900, 772, 12))],          # floor (top face z = 0), runs under the wall
        [('add', ('box', (0, 206, 375), X, Y, 900, 12, 750))],          # back wall (inner face y = 200)
    ]),
    'LINK0_base': dict(material='Steel', pieces=[
        [('add', ('box', (0, BASE_Y, 5), X, Y, 220, 220, 10))],          # base plate, bottom face = FEA fixed support
        [('add', ('cyl', (0, BASE_Y, 10), (0, BASE_Y, 50), 62)),         # yaw bearing housing
         ('cut', ('cyl', (0, BASE_Y, 9), (0, BASE_Y, 51), 30))],
    ]),
    'LINK1_yaw_column': dict(material='Aluminum 6061', pieces=[
        [('add', ('cyl', (0, BASE_Y, 50), (0, BASE_Y, 62), 75)),         # turntable (J1 capstan rim)
         ('cut', ('cyl', (0, BASE_Y, 49), (0, BASE_Y, 63), 20))],
        [('add', ('box', (0, BASE_Y, 65), X, Y, 56, 56, 6))],            # column foot plate z 62..68
        [('add', ('box', (0, BASE_Y, 154), X, Y, 50, 50, 172)),          # column square tube z 68..240
         ('cut', ('box', (0, BASE_Y, 154), X, Y, 42, 42, 174))],
        [('add', ('box', (0, BASE_Y, 236), X, Y, 76, 50, 8))],           # top plate z 232..240 (80 mm below pivot)
        [('add', ('box', (34, BASE_Y, 298.5), X, Y, 8, 90, 133))],       # right clevis plate x 30..38, z 232..365
        [('add', ('box', (-34, BASE_Y, 298.5), X, Y, 8, 90, 133))],      # left clevis plate
    ]),
    'LINK2_shoulder_outer': dict(material='Aluminum 6061', pieces=[
        [('add', ('cyl', (-30, BASE_Y, SH_Z), (30, BASE_Y, SH_Z), 24))],  # shoulder hub, faces touch clevis
        [('add', ('box', (0, -25, SH_Z), X, Y, 40, 350, 40)),            # outer stage tube y -200..150
         ('cut', ('box', (0, -25, SH_Z), X, Y, 34, 352, 34))],
        [('add', ('box', (0, -193, SH_Z), X, Y, 52, 14, 52)),            # front collar (ring)
         ('cut', ('box', (0, -193, SH_Z), X, Y, 34, 16, 34))],
        [('add', ('box', (0, 143, SH_Z), X, Y, 52, 14, 52))],            # tail collar / cable anchor
    ]),
    'LINK3_telescope_inner': dict(material='Steel', pieces=[
        [('add', ('box', (0, -95, SH_Z), X, Y, 34, 270, 34)),            # inner stage y -230..40, slides in outer
         ('cut', ('box', (0, -95, SH_Z), X, Y, 29, 272, 29))],
        [('add', ('box', (20, -245, SH_Z), X, Y, 6, 50, 40))],           # wrist clevis plate x 17..23, y -270..-220
        [('add', ('box', (-20, -245, SH_Z), X, Y, 6, 50, 40))],
    ]),
    'LINK4_wrist_pitch': dict(material='Aluminum 6061', pieces=[
        [('add', ('cyl', (-17, J4_Y, SH_Z), (17, J4_Y, SH_Z), 17))],     # wrist pivot, faces touch clevis
        [('add', ('box', (0, -282.5, SH_Z), X, Y, 32, 55, 36))],         # wrist body y -310..-255
    ]),
    'LINK5_roll_gripper': dict(material='Aluminum 6061', pieces=[
        [('add', ('cyl', (0, J5_Y, SH_Z), (0, -318, SH_Z), 28))],        # roll flange (J5 capstan)
        [('add', ('cyl', (0, -318, SH_Z), (0, -330, SH_Z), 36))],        # palm; front face = FEA load face
    ] + [finger(a) for a in (0, 120, 240)]),
}

# Joints: (name, type, moving link, parent link, pivot point mm, axis, (min, max)) ; deg or mm
JOINTS = [
    ('J1_base_yaw',       'revolute', 'LINK1_yaw_column',      'LINK0_base',            (0, BASE_Y, 0),     'Z', (-120, 120)),
    ('J2_shoulder_pitch', 'revolute', 'LINK2_shoulder_outer',  'LINK1_yaw_column',      (0, BASE_Y, SH_Z),  'X', (-60, 40)),   # + = arm down (check sign in Fusion)
    ('J3_telescope',      'slider',   'LINK3_telescope_inner', 'LINK2_shoulder_outer',  (0, BASE_Y, SH_Z),  'Y', (-200, 0)),
    ('J4_wrist_pitch',    'revolute', 'LINK4_wrist_pitch',     'LINK3_telescope_inner', (0, J4_Y, SH_Z),    'X', (-90, 90)),
    ('J5_wrist_roll',     'revolute', 'LINK5_roll_gripper',    'LINK4_wrist_pitch',     (0, J5_Y, SH_Z),    'Y', (-180, 180)),
]
