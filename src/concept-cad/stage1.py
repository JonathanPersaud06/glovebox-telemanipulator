import os
from arm import *
HOME = dict(yaw=0, pitch=10, ext=100, wpitch=0, roll=0)
parts, F = arm_parts(HOME)
gb = glovebox()
os.makedirs('out/stage1', exist_ok=True)
for name,(m,c) in {**parts, **gb}.items():
    write_stl(m, f'out/stage1/{name}.stl', name)
write_stl(merge([m for m,_ in parts.values()]), 'out/stage1/ARM_ASSEMBLY_home_pose.stl', 'arm')
print(len(parts), 'arm parts')
arm_only=[(m,c) for m,c in parts.values()]
zrender(arm_only, 'out/stage1/preview_arm_iso.png', eye=(-700,-1000,650), target=(0,-120,230), fov=34, title='Stage 1: bare arm (home pose)')
zrender(arm_only, 'out/stage1/preview_arm_side.png', eye=(1500,-180,260), target=(0,-180,260), fov=30, title='Side view')

# context + pose study
POSES = {'home': HOME,
         'reach_far_forward': dict(yaw=0, pitch=0, ext=120, wpitch=0, roll=0),
         'floor_pick_front_left': dict(yaw=30, pitch=-30, ext=200, wpitch=45, roll=0),
         'high_right': dict(yaw=-40, pitch=35, ext=60, wpitch=-30, roll=90)}
ctx=[(m,c) for m,c in gb.values()]
for nm, pose in POSES.items():
    pp,_=arm_parts(pose)
    zrender([gb['glovebox_floor'], gb['glovebox_back_wall']]+[(m,c) for m,c in pp.values()],
            f'out/stage1/pose_{nm}.png', eye=(-900,-1500,800), target=(0,-150,250), fov=36, title=f'Pose: {nm}')
    write_stl(merge([m for m,_ in pp.values()]), f'out/stage1/ARM_ASSEMBLY_{nm}.stl')
