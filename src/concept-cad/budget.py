"""Preliminary torque budget + starter BOM. ALL loads are assumptions until glovebox research sets them."""
import csv, os
from drive import *

def vol_com(m):
    t = m.V[m.F]; v = np.einsum('ij,ij->i', t[:,0], np.cross(t[:,1], t[:,2])) / 6
    V = v.sum(); c = (v[:,None] * (t.sum(1)/4)).sum(0) / V if abs(V) > 1e-9 else t.mean((0,1))
    return abs(V), c

RHO = {'alu': 2.70e-6, 'steel': 7.85e-6}   # kg/mm^3 (6061 Al, steel)
STEEL_PARTS = {'J3_inner_stage', 'J2_shoulder_hub_and_axle'}
PAYLOAD = 1.0   # kg  ASSUMPTION: human-range one-handed glovebox object; revise after research
G = 9.81
EFF = 0.5       # ASSUMPTION: sheathed pull-pull cable efficiency (friction), conservative
NEO_T_CONT = 0.5   # N*m usable continuous at motor (~20 A of 105 A stall; empirical stall 2.6 N*m per REV)

# worst case: arm horizontal, fully extended
pose = dict(yaw=0, pitch=0, ext=P['ext_max'], wpitch=0, roll=0)
parts, F = arm_parts(pose)
mass = {}; com = {}
for k, (m, c) in parts.items():
    v, cc = vol_com(m); mass[k] = v * (RHO['steel'] if k in STEEL_PARTS else RHO['alu']); com[k] = cc
shoulder = pt(F['shoulder'], (0,0,0)); wrist = pt(F['wrist'], (0,0,0))
grip_c = pt(F['roll'], (0, -60, 0))
moving_sh = [k for k in parts if k.startswith(('J2','J3','J4','J5','gripper'))]
T_sh = 1e-3*(sum(mass[k]*G*abs(com[k][1]-shoulder[1]) for k in moving_sh) + PAYLOAD*G*abs(grip_c[1]-shoulder[1]))
moving_wr = [k for k in parts if k.startswith(('J4_wrist_body','J5','gripper'))]
T_wr = 1e-3*(sum(mass[k]*G*abs(com[k][1]-wrist[1]) for k in moving_wr) + PAYLOAD*G*abs(grip_c[1]-wrist[1]))
# telescope: worst case arm pointing straight up, push inner stage + wrist + payload; friction 30 N ASSUMPTION
m_tel = sum(mass[k] for k in parts if k.startswith(('J3_inner','J4','J5','gripper'))) + PAYLOAD
F_tel = m_tel*G + 30
T_tel_drum = F_tel * 0.015
# yaw: accelerate arm inertia 2 rad/s^2 + bearing friction 1 N*m ASSUMPTION
I_yaw = sum(mass[k]*((com[k][0])**2 + (com[k][1]-P['base_y'])**2)*1e-6 for k in parts if not k.startswith(('base','yaw_')))
I_yaw += PAYLOAD*((grip_c[1]-P['base_y'])*1e-3)**2
T_yaw = I_yaw*2.0 + 1.0
T_roll = 0.5          # ASSUMPTION: off-axis payload twisting
T_grip = 40 * 0.010   # 40 N closing cable tension on r=10 mm drum ASSUMPTION

joint_pulley = {'J1_yaw': 75, 'J2_shoulder': 45, 'J4_wrist_pitch': 17, 'J5_wrist_roll': 28}
rows = []
loads = {'J1_yaw': T_yaw, 'J2_shoulder': T_sh, 'J3_telescope': None, 'J4_wrist_pitch': T_wr, 'J5_wrist_roll': T_roll, 'gripper': None}
for name, pidx, r_drum, stages in MODULES:
    gear = int(np.prod(stages))
    if name == 'J3_telescope':
        T_drum = T_tel_drum; load_txt = f'{F_tel:.0f} N push'
    elif name == 'gripper':
        T_drum = T_grip; load_txt = '40 N cable'
    else:
        T_joint = loads[name]; T_drum = T_joint * r_drum / joint_pulley[name]; load_txt = f'{T_joint:.1f} N*m'
    T_motor = T_drum / gear / EFF
    rows.append([name, load_txt, r_drum, ' x '.join(f'{s}:1' for s in stages), gear, round(float(T_motor), 3),
                 round(100 * T_motor / NEO_T_CONT), 'OK' if T_motor <= NEO_T_CONT else 'RAISE RATIO'])
os.makedirs('out', exist_ok=True)
with open('out/TORQUE_BUDGET_preliminary.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['# Preliminary gravity/torque budget. Assumptions: payload 1 kg, cable efficiency 50%, NEO usable 0.5 N*m continuous (~20 A). Replace with FEA + real loads.'])
    w.writerow(['Joint', 'Worst-case load', 'Drum radius (mm)', 'MAXPlanetary stages', 'Gear ratio', 'Motor torque needed (N*m)', '% of 0.5 N*m budget', 'Status'])
    w.writerows(rows)
print('moving arm mass (kg):', round(sum(mass[k] for k in moving_sh), 2))
for r in rows: print(r)

# ---------------- starter BOM ----------------
bom = [
 # item, part number, qty, unit price, source/notes
 ('NEO 2.0 Brushless Motor', 'REV-21-1653', 6, 55.00, 'revrobotics.com; one per joint + gripper'),
 ('SPARK MAX Motor Controller', 'REV-11-2158', 6, 100.00, 'revrobotics.com'),
 ('MAXPlanetary System Kit (base)', 'MAXPlanetary System Kit', 6, 36.00, 'revrobotics.com; check NEO 2.0 compatibility'),
 ('MAXPlanetary NEO 2.0 Input Kit', 'REV-21-2147', 6, 15.25, 'revrobotics.com; needed for NEO 2.0'),
 ('MAXPlanetary 5:1 Cartridge', 'REV-21-2103', 4, 29.00, 'J1 x2, J2 x2'),
 ('MAXPlanetary 4:1 Cartridge', 'REV-21-2102', 4, 29.00, 'J3, J4, J5, gripper'),
 ('MAXPlanetary 3:1 Cartridge', 'REV-21-2101', 4, 29.00, 'J3, J4, J5, gripper'),
 ('Shoulder holding brake OR counterbalance spring', 'MAXPlanetary 1:1 Brake Cartridge (option)', 1, 100.00, 'Avoid holding the arm up at motor stall'),
 ('Capstan drums, joint pulleys, idlers', 'custom (machined Al)', 1, None, 'Quote after CAD'),
 ('Cable, sheath housing, ferrules, tensioners', 'TBD (bike/Bowden hardware or McMaster)', 1, None, '11 runs; price after routing lengths known'),
 ('Sealed wall bulkhead plate + gaskets', 'custom', 1, None, 'Facility-specific'),
 ('Arm structure: square tube, plates, bearings, fasteners', 'TBD', 1, None, 'From CAD BOM export'),
 ('Glovebox, power supply, E-stop, wiring', 'TBD', 1, None, 'Electronics design (your schematic)'),
]
with open('out/BOM_starter.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['Item', 'Part number', 'Qty', 'Unit price (USD)', 'Extended (USD)', 'Source / notes'])
    total = 0
    for it, pn, q, u, n in bom:
        ext = None if u is None else round(q*u, 2); total += ext or 0
        w.writerow([it, pn, q, '' if u is None else f'{u:.2f}', '' if ext is None else f'{ext:.2f}', n])
    w.writerow(['SUBTOTAL (priced items only)', '', '', '', f'{total:.2f}', 'Prices from revrobotics.com, Dec 2026; TBD lines not included'])
print('priced subtotal', total)
