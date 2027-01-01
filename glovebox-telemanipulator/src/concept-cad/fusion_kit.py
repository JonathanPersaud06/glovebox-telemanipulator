"""Export one STL per rigid link at the ZERO pose (all joint axes world-aligned) for jointing in Fusion 360."""
import os
from drive import *
Z = dict(yaw=0, pitch=0, ext=0, wpitch=0, roll=0)
arm,F = arm_parts(Z); ten = tendon_parts(Z); drv = drive_parts(); gb = glovebox()
LINKS = {
 'LINK0_ground_GROUND_THIS': [gb[k] for k in gb] + [arm['base_plate'], arm['yaw_bearing_housing'],
     ten['wall_bulkhead_plate'], ten['wall_bulkhead_ferrules_x11']] +
     [v for k,v in drv.items() if k not in ('cables_outside','sheaths_outside_box')],
 'LINK1_yaw_turntable_column': [arm['J1_turntable'], arm['J1_column_and_shoulder_clevis'], ten['J1_cable_guide_groove']],
 'LINK2_shoulder_outer_stage': [arm['J2_shoulder_hub_and_axle'], ten['J2_capstan_pulley_r45'], arm['J3_outer_stage'], ten['J3_idler_pulleys_x2']],
 'LINK3_telescope_inner_stage': [arm['J3_inner_stage'], ten['J3_cable_anchor_block'], arm['J4_wrist_clevis']],
 'LINK4_wrist_pitch_body': [arm['J4_wrist_body'], ten['J4_capstan_pulley_r17']],
 'LINK5_roll_and_gripper': [arm['J5_roll_flange'], ten['J5_capstan_groove'], arm['gripper_palm'], arm['gripper_fingers_x3'], ten['gripper_return_spring']],
}
od='out/fusion_zero_pose'; os.makedirs(od, exist_ok=True)
for n, items in LINKS.items(): write_stl(merge([m for m,_ in items]), f'{od}/{n}.stl', n)
print('J1', pt(F['yaw'],(0,0,0)).round(1)); print('J2', pt(F['shoulder'],(0,0,0)).round(1))
print('J4', pt(F['wrist'],(0,0,0)).round(1)); print('J5', pt(F['roll'],(0,0,0)).round(1))
cols=['9AA3AE','EA580C','C9D1DA','7DD3FC','F59E0B','2563EB']
zrender([(merge([m for m,_ in it]), c) for (n,it),c in zip(LINKS.items(),cols)], f'{od}/LINKS_color_coded.png',
        eye=(-1100,-1300,850), target=(0,50,250), fov=40, title='Fusion kit: 6 links (each color = one component)')
