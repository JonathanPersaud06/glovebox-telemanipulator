"""Tiny numpy mesh modeler: primitives, transforms, binary STL, quick renders. Units: mm."""
import numpy as np
import struct


class Mesh:
    def __init__(self, V=None, F=None):
        self.V = np.zeros((0, 3)) if V is None else np.asarray(V, float)
        self.F = np.zeros((0, 3), int) if F is None else np.asarray(F, int)

    def __add__(self, o):
        return Mesh(np.vstack([self.V, o.V]), np.vstack([self.F, o.F + len(self.V)]))

    def T(self, M):
        V = np.c_[self.V, np.ones(len(self.V))] @ M.T
        return Mesh(V[:, :3], self.F.copy())

    def bbox(self):
        return self.V.min(0), self.V.max(0)


def merge(meshes):
    out = Mesh()
    for m in meshes:
        out = out + m
    return out


# ---------- transforms
def tr(x=0, y=0, z=0):
    M = np.eye(4); M[:3, 3] = (x, y, z); return M


def rx(deg):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a)
    M = np.eye(4); M[1:3, 1:3] = [[c, -s], [s, c]]; return M


def ry(deg):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a)
    M = np.eye(4); M[0, 0], M[0, 2], M[2, 0], M[2, 2] = c, s, -s, c; return M


def rz(deg):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a)
    M = np.eye(4); M[:2, :2] = [[c, -s], [s, c]]; return M


def chain(*Ms):
    out = np.eye(4)
    for M in Ms:
        out = out @ M
    return out


def align_z_to(d):
    """Rotation taking +z onto direction d."""
    d = np.asarray(d, float); d = d / np.linalg.norm(d)
    z = np.array([0, 0, 1.0]); v = np.cross(z, d); c = z @ d
    M = np.eye(4)
    if np.linalg.norm(v) < 1e-9:
        if c < 0: M[:3, :3] = np.diag([1, -1, -1])
        return M
    vx = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    M[:3, :3] = np.eye(3) + vx + vx @ vx * (1 / (1 + c))
    return M


# ---------- primitives
def box(sx, sy, sz, cx=0, cy=0, cz=0):
    x, y, z = sx / 2, sy / 2, sz / 2
    V = np.array([[-x, -y, -z], [x, -y, -z], [x, y, -z], [-x, y, -z],
                  [-x, -y, z], [x, -y, z], [x, y, z], [-x, y, z]]) + (cx, cy, cz)
    F = [[0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7], [0, 1, 5], [0, 5, 4],
         [1, 2, 6], [1, 6, 5], [2, 3, 7], [2, 7, 6], [3, 0, 4], [3, 4, 7]]
    return Mesh(V, F)


def ring(r_out, r_in, h, n=48, z0=0.0):
    """Annular cylinder (or solid if r_in==0) along +z from z0 to z0+h."""
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    co, si = np.cos(a), np.sin(a)
    V, F = [], []
    if r_in <= 0:
        V = [[r_out * c, r_out * s, z0] for c, s in zip(co, si)] + \
            [[r_out * c, r_out * s, z0 + h] for c, s in zip(co, si)] + [[0, 0, z0], [0, 0, z0 + h]]
        b, t = 2 * n, 2 * n + 1
        for i in range(n):
            j = (i + 1) % n
            F += [[i, j, n + j], [i, n + j, n + i], [b, j, i], [t, n + i, n + j]]
        return Mesh(V, F)
    for r in (r_out, r_in):
        V += [[r * c, r * s, z0] for c, s in zip(co, si)]
        V += [[r * c, r * s, z0 + h] for c, s in zip(co, si)]
    ob, ot, ib, it = 0, n, 2 * n, 3 * n
    for i in range(n):
        j = (i + 1) % n
        F += [[ob + i, ob + j, ot + j], [ob + i, ot + j, ot + i]]      # outer
        F += [[ib + i, it + j, ib + j], [ib + i, it + i, it + j]]      # inner
        F += [[ot + i, ot + j, it + j], [ot + i, it + j, it + i]]      # top
        F += [[ob + i, ib + j, ob + j], [ob + i, ib + i, ib + j]]      # bottom
    return Mesh(V, F)


def cyl(r, h, n=40, z0=0.0):
    return ring(r, 0, h, n, z0)


def cyl_between(p0, p1, r, n=24):
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    L = np.linalg.norm(p1 - p0)
    return cyl(r, L, n).T(chain(tr(*p0), align_z_to(p1 - p0)))


def sqtube(w, t, L, y0=0.0):
    """Square tube along -y from y0 to y0-L (w outer, t wall)."""
    yc = y0 - L / 2
    return merge([box(w, L, t, 0, yc, w / 2 - t / 2), box(w, L, t, 0, yc, -w / 2 + t / 2),
                  box(t, L, w - 2 * t, w / 2 - t / 2, yc, 0), box(t, L, w - 2 * t, -w / 2 + t / 2, yc, 0)])


def pulley(r, w, groove=2.0, bore=4.0, n=48):
    """Grooved pulley along +z centered at z=0."""
    f = 1.5
    return merge([ring(r + groove, bore, f, n, -w / 2), ring(r, bore, w - 2 * f, n, -w / 2 + f),
                  ring(r + groove, bore, f, n, w / 2 - f)])


def polyline_tube(pts, r, n=12):
    return merge([cyl_between(a, b, r, n) for a, b in zip(pts[:-1], pts[1:])] +
                 [cyl(r, 0.01, n).T(tr(*p)) for p in pts[1:-1]])


# ---------- io
def write_stl(mesh, path, name='part'):
    V, F = mesh.V, mesh.F
    tri = V[F]
    nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    ln = np.linalg.norm(nrm, axis=1, keepdims=True); ln[ln == 0] = 1; nrm = nrm / ln
    with open(path, 'wb') as fh:
        fh.write(name.encode()[:80].ljust(80, b' '))
        fh.write(struct.pack('<I', len(F)))
        data = np.zeros(len(F), dtype=[('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
        data['n'] = nrm; data['v'] = tri
        fh.write(data.tobytes())


def render(parts, path, elev=22, azim=-58, title=None, size=(9, 7), lims=None, alpha_parts=(), zoom=0.62):
    """parts: list of (mesh, hexcolor)."""
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    fig = plt.figure(figsize=size, dpi=110)
    ax = fig.add_subplot(111, projection='3d')
    light = np.array([0.4, -0.6, 0.7]); light /= np.linalg.norm(light)
    allV = []
    for i, (m, col) in enumerate(parts):
        tri = m.V[m.F]
        nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        ln = np.linalg.norm(nrm, axis=1, keepdims=True); ln[ln == 0] = 1
        shade = 0.45 + 0.55 * np.abs((nrm / ln) @ light)
        base = np.array([int(col[k:k + 2], 16) / 255 for k in (0, 2, 4)])
        fc = np.clip(base[None] * shade[:, None], 0, 1)
        a = 0.12 if i in alpha_parts else 1.0
        pc = Poly3DCollection(tri, facecolors=np.c_[fc, np.full(len(fc), a)], linewidths=0)
        ax.add_collection3d(pc); allV.append(m.V)
    allV = np.vstack(allV)
    lo, hi = (allV.min(0), allV.max(0)) if lims is None else lims
    c = (lo + hi) / 2; r = (hi - lo).max() / 2 * zoom
    ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
    ax.set_box_aspect((1, 1, 1)); ax.view_init(elev, azim); ax.set_axis_off()
    if title: ax.set_title(title, fontsize=12)
    fig.tight_layout(); fig.savefig(path); plt.close(fig)


def zrender(parts, path, eye, target, fov=40, W=1100, H=800, ss=2, title=None):
    """Z-buffered render via ./zr. parts: list of (mesh, hexcolor)."""
    import subprocess, os
    from PIL import Image, ImageDraw
    tris, cols = [], []
    for m, col in parts:
        rgb = [int(col[k:k + 2], 16) / 255 for k in (0, 2, 4)]
        tris.append(m.V[m.F].reshape(-1, 9)); cols.append(np.tile(rgb, (len(m.F), 1)))
    T = np.hstack([np.vstack(tris), np.vstack(cols)]).astype('<f4')
    hdr = np.array([W, H, ss, *eye, *target, fov, len(T), 0], '<f4')
    exe = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'zr')
    out = subprocess.run([exe], input=hdr.tobytes() + T.tobytes(), capture_output=True, check=True).stdout
    i = out.index(b'255\n') + 4
    img = Image.frombytes('RGB', (W, H), out[i:])
    if title:
        from PIL import ImageFont
        try: fnt = ImageFont.load_default(size=30)
        except TypeError: fnt = None
        ImageDraw.Draw(img).text((28, 22), title, fill=(17, 24, 39), font=fnt)
    img.save(path)
