"""Offline check of arm_spec: sample each link as points, pose the chain, look for link-to-link overlap."""
import sys, itertools, numpy as np
sys.path.insert(0, '.')
from arm_spec import LINKS, JOINTS

STEP, EPS = 2.0, 0.6


def inside(prim, P):
    if prim[0] == 'box':
        _, c, l, w, L, W, H = prim
        l, w = np.array(l, float), np.array(w, float); h = np.cross(l, w)
        d = P - np.array(c, float)
        return (np.abs(d @ l) < L / 2 - EPS) & (np.abs(d @ w) < W / 2 - EPS) & (np.abs(d @ h) < H / 2 - EPS)
    _, p1, p2, r = prim
    p1, p2 = np.array(p1, float), np.array(p2, float); ax = p2 - p1; Ln = np.linalg.norm(ax); ax /= Ln
    d = P - p1; t = d @ ax; rad = np.linalg.norm(d - np.outer(t, ax), axis=1)
    return (t > EPS) & (t < Ln - EPS) & (rad < r - EPS)


def bounds(prim):
    if prim[0] == 'box':
        _, c, l, w, L, W, H = prim
        e = np.abs(np.array(l)) * L / 2 + np.abs(np.array(w)) * W / 2 + np.abs(np.cross(l, w)) * H / 2
        return np.array(c) - e, np.array(c) + e
    _, p1, p2, r = prim
    a = np.minimum(p1, p2) - r; b = np.maximum(p1, p2) + r
    return a, b


def sample(link):
    pts = []
    for piece in LINKS[link]['pieces']:
        adds = [p for m, p in piece if m == 'add']; cuts = [p for m, p in piece if m == 'cut']
        lo = np.min([bounds(p)[0] for p in adds], 0); hi = np.max([bounds(p)[1] for p in adds], 0)
        g = [np.arange(lo[i] + STEP / 2, hi[i], STEP) for i in range(3)]
        P = np.stack(np.meshgrid(*g, indexing='ij'), -1).reshape(-1, 3)
        m = np.zeros(len(P), bool)
        for a in adds: m |= inside(a, P)
        for c in cuts: m &= ~inside(c, P)
        pts.append(P[m])
    return np.vstack(pts)


def R(axis, deg, piv):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a)
    M = {'X': [[1, 0, 0], [0, c, -s], [0, s, c]], 'Y': [[c, 0, s], [0, 1, 0], [-s, 0, c]], 'Z': [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[axis]
    T = np.eye(4); T[:3, :3] = M; piv = np.array(piv, float); T[:3, 3] = piv - np.array(M) @ piv
    return T


def joint_T(j, v):
    name, typ, child, parent, piv, axis, lim = j
    if typ == 'slider':
        T = np.eye(4); T['XYZ'.index(axis), 3] = v; return T
    return R(axis, v, piv)


CHAIN = ['LINK0_base', 'LINK1_yaw_column', 'LINK2_shoulder_outer', 'LINK3_telescope_inner', 'LINK4_wrist_pitch', 'LINK5_roll_gripper']
S = {k: sample(k) for k in CHAIN}


def member(link, P):
    m = np.zeros(len(P), bool)
    for piece in LINKS[link]['pieces']:
        pm = np.zeros(len(P), bool)
        for mode, p in piece:
            if mode == 'add': pm |= inside(p, P)
        for mode, p in piece:
            if mode == 'cut': pm &= ~inside(p, P)
        m |= pm
    return m


def transforms(pose):
    T = np.eye(4); out = {'GLOVEBOX_reference': np.eye(4), 'LINK0_base': np.eye(4)}
    for j, v in zip(JOINTS, pose):
        T = T @ joint_T(j, v); out[j[2]] = T.copy()
    return out


def overlaps(pose):
    Ts = transforms(pose); res = []
    for a, b in itertools.combinations(list(Ts), 2):
        if b == 'GLOVEBOX_reference': a, b = b, a
        if b not in S: continue
        Pw = (np.c_[S[b], np.ones(len(S[b]))] @ Ts[b].T)
        Pa = (Pw @ np.linalg.inv(Ts[a]).T)[:, :3]
        n = int(member(a, Pa).sum())
        if n: res.append((a, b, n))
    return res


POSES = {'zero': (0, 0, 0, 0, 0), 'full_reach': (0, 0, -200, 0, 0), 'arm_up': (0, -45, -100, 60, 90),
         'arm_down_floor': (30, 40, -200, 60, 0), 'wrist_extremes': (0, 0, -200, -90, 180),
         'J2_min': (0, -60, 0, 0, 0), 'J2_max': (0, 40, 0, 0, 0)}
for n, pose in POSES.items():
    print(n, pose, overlaps(pose) or 'no overlap')
rho = {'Steel': 7.85e-6, 'Aluminum 6061': 2.7e-6}
for k in CHAIN[1:]:
    print(k, round(len(S[k]) * STEP ** 3 * rho[LINKS[k]['material']], 3), 'kg')

print('shoulder sweep vs column:')
bad=[]
for ext in (0, -100, -200):
    for a in range(-60, 41, 5):
        o=[x for x in overlaps((0,a,ext,0,0)) if x[0]!='GLOVEBOX_reference']
        if o: bad.append((a,ext,o))
print(bad or 'clear through -60..+40 at ext 0/100/200')
print('floor contact (gripper/arm vs floor), wrist straight:')
for ext in (0, -100, -200):
    ok=[a for a in range(0,41,5) if not [x for x in overlaps((0,a,ext,0,0)) if x[0]=='GLOVEBOX_reference']]
    print(' ext', -ext, 'mm: arm-down angles clear of floor up to', max(ok), 'deg')
