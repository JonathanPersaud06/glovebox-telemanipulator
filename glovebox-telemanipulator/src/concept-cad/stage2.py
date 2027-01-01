import os
from tendons import *
HOME = dict(yaw=0, pitch=10, ext=100, wpitch=0, roll=0)
arm,_ = arm_parts(HOME); ten = tendon_parts(HOME); gb = glovebox()
os.makedirs('out/stage2', exist_ok=True)
for name,(m,c) in ten.items(): write_stl(m, f'out/stage2/{name}.stl', name)
write_stl(merge([m for m,_ in list(arm.values())+list(ten.values())]), 'out/stage2/ARM_WITH_TENDONS_home_pose.stl')
allp = [(m,c) for m,c in arm.values()] + [(m,c) for m,c in ten.values()]
zrender([gb['glovebox_floor'], gb['glovebox_back_wall']] + allp, 'out/stage2/preview_tendons_iso.png',
        eye=(-900,-1300,750), target=(0,-60,230), fov=34, title='Stage 2: cable drive + wall bulkhead')
zrender(allp, 'out/stage2/preview_tendons_rear.png', eye=(900,700,700), target=(0,0,230), fov=36, title='Rear: sheaths to bulkhead')
zrender(allp, 'out/stage2/preview_shoulder_closeup.png', eye=(420,-260,470), target=(30,0,300), fov=40, title='Shoulder capstan + telescope idlers')
zrender(allp, 'out/stage2/preview_wrist_closeup.png', eye=(380,-720,560), target=(0,-410,395), fov=26, title='Wrist pitch/roll capstans + gripper cable')
