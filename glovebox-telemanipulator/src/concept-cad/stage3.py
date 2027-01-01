import os
from drive import *
HOME = dict(yaw=0, pitch=10, ext=100, wpitch=0, roll=0)
arm,_ = arm_parts(HOME); ten = tendon_parts(HOME); drv = drive_parts(); gb = glovebox()
os.makedirs('out/stage3', exist_ok=True)
for name,(m,c) in drv.items(): write_stl(m, f'out/stage3/{name}.stl', name)
everything = list(arm.values())+list(ten.values())+list(drv.values())
write_stl(merge([m for m,_ in everything]), 'out/stage3/FULL_SYSTEM_home_pose.stl')
wall = gb['glovebox_back_wall']
zrender([gb['glovebox_floor'], (wall[0], 'B8C0CC')] + everything, 'out/stage3/preview_full_front.png',
        eye=(-950,-1250,800), target=(0,0,230), fov=38, title='Stage 3: full system (arm inside, drives outside)')
zrender(everything + [(wall[0], 'B8C0CC')], 'out/stage3/preview_drive_pack_rear.png',
        eye=(700,1300,750), target=(0,250,220), fov=36, title='Drive pack behind the wall')
zrender(everything, 'out/stage3/preview_drive_pack_top.png', eye=(-300,400,1300), target=(0,260,200), fov=40,
        title='Top: sheaths from bulkhead to drums')
