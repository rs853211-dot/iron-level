"""Building kit for the gym machines: real parts in metres, rendered with Blender Cycles (pip package bpy).
Axes: x right, y away from the person's side (the back of the machine is +y), z up. Map: image up = +y."""
import math
import bpy
import numpy as np
from mathutils import Vector, Matrix, Euler

V = Vector
MAT = {}


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MAT.clear()


# ---------- materials ----------
def _mat(name, color, metal=0.0, rough=0.5, coat=0.0, bump=0.0, bscale=400, alpha=1.0, emit=0):
    if name in MAT:
        return MAT[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Alpha"].default_value = alpha
    if emit:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = emit
    if bump:
        t = nt.nodes.new("ShaderNodeTexCoord")
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = bscale
        k = nt.nodes.new("ShaderNodeBump")
        k.inputs["Strength"].default_value = bump
        k.inputs["Distance"].default_value = 0.002
        nt.links.new(t.outputs["Object"], n.inputs["Vector"])
        nt.links.new(n.outputs["Fac"], k.inputs["Height"])
        nt.links.new(k.outputs["Normal"], b.inputs["Normal"])
    MAT[name] = m
    return m


FRAME = lambda: _mat("frame", (0.37, 0.38, 0.395), 0.35, 0.38, 0.25)          # Life Fitness: platinum powder coat
FRAMEH = lambda: _mat("frameh", (0.58, 0.58, 0.565), 0.05, 0.48, 0.12)         # Hammer Strength: light grey powder coat
DARK = lambda: _mat("dark", (0.055, 0.056, 0.058), 0.2, 0.42, 0.15)          # graphite covers, black frames
VINYL = lambda: _mat("vinyl", (0.040, 0.040, 0.042), 0, 0.46, 0.12, 0.35, 260)
GREYV = lambda: _mat("greyv", (0.25, 0.246, 0.236), 0, 0.48, 0.12, 0.35, 260)  # grey vinyl of the black Life Fitness benches
RUBBER = lambda: _mat("rubber", (0.022, 0.022, 0.023), 0, 0.72, 0, 0.3, 300)
FOAM = lambda: _mat("foam", (0.030, 0.030, 0.031), 0, 0.6, 0, 0.3, 220)
CHROME = lambda: _mat("chrome", (0.80, 0.81, 0.82), 1, 0.16)
STEEL = lambda: _mat("steel", (0.42, 0.43, 0.44), 1, 0.34)
IRON = lambda: _mat("iron", (0.075, 0.076, 0.078), 0.4, 0.5, 0, 0.3, 90)
SMOKE = lambda: _mat("smoke", (0.02, 0.02, 0.022), 0, 0.12, 0.6)
WHITE = lambda: _mat("white", (0.8, 0.8, 0.78), 0, 0.5)
SCREEN = lambda: _mat("screen", (0.10, 0.13, 0.15), 0, 0.15, 0.8)
WOOD = lambda: _mat("wood", (0.23, 0.165, 0.11), 0, 0.7)
TURF = lambda: _mat("turf", (0.17, 0.175, 0.17), 0, 0.95, 0, 1.0, 180)
CANVAS = lambda: _mat("canvas", (0.10, 0.10, 0.102), 0, 0.5, 0.15, 0.4, 120)
TREADM = lambda: _mat("treadm", (0.24, 0.245, 0.25), 0.8, 0.42)


# ---------- parts ----------
def _add(me_or_cu, mat, name="p"):
    o = bpy.data.objects.new(name, me_or_cu)
    bpy.context.scene.collection.objects.link(o)
    me_or_cu.materials.append(mat)
    return o


def _smooth(o, bev=None, seg=3, sub=0, angle=35):
    if bev:
        m = o.modifiers.new("b", "BEVEL")
        m.width, m.segments, m.limit_method, m.angle_limit = bev, seg, "ANGLE", math.radians(angle)
        m.harden_normals = False
    if sub:
        m = o.modifiers.new("s", "SUBSURF")
        m.levels = m.render_levels = sub
    for p in o.data.polygons:
        p.use_smooth = True


def rot(x=0, y=0, z=0):
    return Euler((math.radians(x), math.radians(y), math.radians(z))).to_matrix().to_4x4()


def box(c, s, mat, bev=0.012, r=None, seg=3):
    x, y, z = (v / 2 for v in s)
    me = bpy.data.meshes.new("box")
    me.from_pydata([(a * x, b * y, d * z) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)], [],
                   [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    o = _add(me, mat)
    o.matrix_world = Matrix.Translation(V(c)) @ (r or Matrix())
    _smooth(o, min(bev, min(s) * 0.49), seg)
    return o


def cyl(a, b, r, mat, bev=0.006, n=40, r2=None):
    a, b = V(a), V(b)
    d = b - a
    h = d.length / 2
    r2 = r if r2 is None else r2
    vs, fs = [], []
    for i in range(n):
        t = 2 * math.pi * i / n
        vs += [(math.cos(t) * r, math.sin(t) * r, -h), (math.cos(t) * r2, math.sin(t) * r2, h)]
    for i in range(n):
        j = (i + 1) % n
        fs.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
    fs += [tuple(2 * i for i in reversed(range(n))), tuple(2 * i + 1 for i in range(n))]
    me = bpy.data.meshes.new("cyl")
    me.from_pydata(vs, [], fs)
    o = _add(me, mat)
    o.matrix_world = Matrix.Translation((a + b) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    _smooth(o, min(bev, r * 0.6, h * 0.6), 3, angle=50)
    return o


def ball(c, r, mat, s=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=c, segments=48, ring_count=24, scale=s)
    o = bpy.context.object
    o.data.materials.append(mat)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def torus(c, r, r2, mat, axis=(0, 0, 1)):
    q = V(axis).to_track_quat("Z", "Y").to_euler()
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=r2, location=c, rotation=q, major_segments=64, minor_segments=16)
    o = bpy.context.object
    o.data.materials.append(mat)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def _fillet(pts, f, n=8):
    pts = [V(p) for p in pts]
    if not f or len(pts) < 3:
        return pts
    out = [pts[0]]
    for a, p, b in zip(pts, pts[1:], pts[2:]):
        u, w = (a - p), (b - p)
        k = min(f, u.length * 0.48, w.length * 0.48)
        s, e = p + u.normalized() * k, p + w.normalized() * k
        for i in range(n + 1):
            t = i / n
            out.append(s * (1 - t) ** 2 + p * 2 * t * (1 - t) + e * t * t)
    return out + [pts[-1]]


def _curve(pts, mat, f):
    cu = bpy.data.curves.new("t", "CURVE")
    cu.dimensions = "3D"
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    ps = _fillet(pts, f)
    sp.points.add(len(ps) - 1)
    for q, p in zip(sp.points, ps):
        q.co = (*p, 1)
    sp.use_smooth = True
    return cu, _add(cu, mat)


def tube(pts, r, mat, f=0.08):
    """round tube along points, corners bent with radius f"""
    cu, o = _curve(pts, mat, f)
    cu.bevel_depth, cu.bevel_resolution = r, 6
    return o


def beam(pts, w, h, mat, f=0.07, rr=0.016):
    """rectangular tube with rounded edges; h is its height, w its width"""
    prof = bpy.data.curves.new("prof", "CURVE")
    prof.dimensions = "2D"
    sp = prof.splines.new("POLY")
    q, rr = [], min(rr, w * 0.45, h * 0.45)
    for cx, cy, a0 in ((w / 2 - rr, h / 2 - rr, 0), (-w / 2 + rr, h / 2 - rr, 90), (-w / 2 + rr, -h / 2 + rr, 180), (w / 2 - rr, -h / 2 + rr, 270)):
        for i in range(5):
            t = math.radians(a0 + 22.5 * i)
            q.append((cx + rr * math.cos(t), cy + rr * math.sin(t)))
    sp.points.add(len(q) - 1)
    for a, p in zip(sp.points, q):
        a.co = (*p, 0, 1)
    sp.use_cyclic_u = True
    po = bpy.data.objects.new("prof", prof)
    bpy.context.scene.collection.objects.link(po)
    po.hide_render = True
    cu, o = _curve(pts, mat, f)
    cu.twist_mode = "Z_UP"
    cu.bevel_mode = "OBJECT"
    cu.bevel_object = po
    return o


def bent(pts, w, h, mat, f=0.12, rr=0.016, taper=None):
    """rectangular tube bent in the side plane, w stays along x; beam() twists where such a tube passes the vertical.
    taper: factor for h, given the way along the tube from 0 to 1"""
    ps, rr = _fillet(pts, f, 12), min(rr, w * 0.45, h * 0.45)
    way = [0]
    for p, q in zip(ps, ps[1:]):
        way.append(way[-1] + (q - p).length)
    ring = []
    for cx, cy, a0 in ((w / 2 - rr, h / 2 - rr, 0), (-w / 2 + rr, h / 2 - rr, 90), (-w / 2 + rr, -h / 2 + rr, 180), (w / 2 - rr, -h / 2 + rr, 270)):
        for i in range(5):
            t = math.radians(a0 + 22.5 * i)
            ring.append((cx + rr * math.cos(t), cy + rr * math.sin(t)))
    n, vs, fs = len(ring), [], []
    for i, p in enumerate(ps):
        t = (ps[min(i + 1, len(ps) - 1)] - ps[max(i - 1, 0)]).normalized()
        a = (V((1, 0, 0)) - t * t.x).normalized()
        b = a.cross(t)
        k = taper(way[i] / way[-1]) if taper else 1
        vs += [p + a * x + b * y * k for x, y in ring]
    m = len(ps)
    for i in range(m - 1):
        fs += [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for j in range(n)]
    vs += vs[:n] + vs[(m - 1) * n:m * n]             # the ends have corners of their own, so they stay flat
    fs += [tuple(m * n + j for j in reversed(range(n))), tuple((m + 1) * n + j for j in range(n))]
    me = bpy.data.meshes.new("bent")
    me.from_pydata([tuple(v) for v in vs], [], fs)
    o = _add(me, mat)
    for q in me.polygons[:-2]:
        q.use_smooth = True
    return o


def slab(prof, x, w, mat, f=0.03, bev=0.02, welt=None):
    """block with the side profile [(y, z) …], w wide and centred on x; corners bent with radius f, edges rounded"""
    q = [V((0, *p)) for p in prof]
    m = (q[0] + q[-1]) / 2
    ps = _fillet([m, *q, m], f, 6)[:-1]
    n = len(ps)
    me = bpy.data.meshes.new("slab")
    me.from_pydata([(x + s * w / 2, p.y, p.z) for s in (-1, 1) for p in ps], [],
                   [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)])
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = _add(me, mat)
    _smooth(o, bev, 4, angle=50)
    for q in me.polygons[:2]:
        q.use_smooth = False
    if welt:                                # seam around both sides
        for s in (-1, 1):
            tube([(x + s * (w / 2 - bev * 0.3), p.y, p.z) for p in (*ps, ps[0])], 0.003, welt, 0)
    return o


def pad(c, s, r=None, mat=None, shell=None, piping=True):
    """upholstered pad: crowned vinyl on a thin board; the thinnest side of s is its thickness"""
    r = r or Matrix()
    t = min(range(3), key=lambda i: s[i])
    n = V([1.0 if i == t else 0.0 for i in range(3)])
    M = Matrix.Translation(V(c)) @ r
    ax = [i for i in range(3) if i != t]
    N = 14
    a, b, h = s[ax[0]] / 2, s[ax[1]] / 2, s[t] / 2
    rc = min(a, b) * 0.38
    vs, fs, idx = [], [], {}

    def outline(u, v):                      # square to rounded rectangle
        x, y = u * a, v * b
        dx, dy = abs(x) - (a - rc), abs(y) - (b - rc)
        if dx > 0 and dy > 0:
            m = max(dx, dy)
            l = math.hypot(dx, dy)
            k = m / l
            x, y = math.copysign(a - rc + dx * k, x), math.copysign(b - rc + dy * k, y)
        return x, y
    for side in (1, -1):
        for i in range(N + 1):
            for j in range(N + 1):
                u, v = -1 + 2 * i / N, -1 + 2 * j / N
                u, v = math.sin(u * math.pi / 2), math.sin(v * math.pi / 2)
                x, y = outline(u, v)
                e = max(abs(u), abs(v))
                z = h * (0.62 + 0.38 * (1 - e ** 3.2)) if side == 1 else -h * (0.72 + 0.28 * (1 - e ** 6))
                p = [0, 0, 0]
                p[ax[0]], p[ax[1]], p[t] = x, y, z * 1.0
                idx[side, i, j] = len(vs)
                vs.append(p)
    for i in range(N):
        for j in range(N):
            q = [idx[1, i, j], idx[1, i + 1, j], idx[1, i + 1, j + 1], idx[1, i, j + 1]]
            fs.append(q)
            q = [idx[-1, i, j], idx[-1, i, j + 1], idx[-1, i + 1, j + 1], idx[-1, i + 1, j]]
            fs.append(q)
    rim = [(i, 0) for i in range(N)] + [(N, j) for j in range(N)] + [(i, N) for i in range(N, 0, -1)] + [(0, j) for j in range(N, 0, -1)]
    for k in range(len(rim)):
        p, q = rim[k], rim[(k + 1) % len(rim)]
        fs.append([idx[1, *q], idx[1, *p], idx[-1, *p], idx[-1, *q]])
    me = bpy.data.meshes.new("pad")
    me.from_pydata(vs, [], fs)
    me.update()
    o = _add(me, mat or VINYL())
    o.matrix_world = M
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    _smooth(o, 0.012, 3, angle=50)
    if piping:                              # welt along the top edge: reads as a sewn cover
        for side in (1,):
            pts = []
            for p in rim:
                q = V(vs[idx[side, *p]])
                pts.append(M @ (q * 1.004))
            cu = bpy.data.curves.new("welt", "CURVE")
            cu.dimensions = "3D"
            sp = cu.splines.new("POLY")
            sp.points.add(len(pts) - 1)
            for w, p in zip(sp.points, pts):
                w.co = (*p, 1)
            sp.use_cyclic_u = True
            cu.bevel_depth, cu.bevel_resolution = 0.0045, 3
            _add(cu, _mat("welt", (0.16, 0.16, 0.165), 0, 0.5))
    return o


def roller(c, length, r=0.055, axis="x"):
    d = {"x": V((1, 0, 0)), "y": V((0, 1, 0)), "z": V((0, 0, 1))}.get(axis, axis)
    d = V(d).normalized()
    c = V(c)
    cyl(c - d * length / 2, c + d * length / 2, r, FOAM(), 0.018)
    for s in (-1, 1):
        cyl(c + d * s * length / 2, c + d * s * (length / 2 + 0.012), r * 0.55, STEEL(), 0.003)


def grip(a, b, r=0.018, cap=True):
    a, b = V(a), V(b)
    d = (b - a).normalized()
    cyl(a, b, r, RUBBER(), 0.006)
    if cap:
        cyl(b, b + d * 0.012, r * 1.25, CHROME(), 0.003)
        cyl(a - d * 0.012, a, r * 1.25, CHROME(), 0.003)


def plate(c, axis=(1, 0, 0), r=0.225, t=0.045):
    """rubber plate with a steel hub, a raised rim and three grip slots"""
    c, d = V(c), V(axis).normalized()
    cyl(c - d * t / 2, c + d * t / 2, r, IRON(), 0.008, 64)
    q = d.to_track_quat("Z", "Y")
    for s in (-1, 1):
        f = c + d * s * t / 2
        torus(f, r * 0.90, r * 0.045, IRON(), d)
        cyl(f - d * s * 0.004, f + d * s * 0.004, r * 0.24, STEEL(), 0.003)
        torus(f, r * 0.36, r * 0.02, _mat("ink", (0.55, 0.55, 0.54), 0, 0.5), d)
        for i in range(3):
            a = 2 * math.pi * i / 3 + 0.5
            u = q @ V((math.cos(a), math.sin(a), 0))
            w = q @ V((-math.sin(a), math.cos(a), 0))
            p = f + u * r * 0.64
            tube([p - w * r * 0.2, p + u * r * 0.05, p + w * r * 0.2], r * 0.065, RUBBER(), 0.05)


def horn(p, axis, n=1, r=0.225, length=0.26, t=0.045):
    """weight horn with n plates on it, starting at p and going along axis"""
    p, d = V(p), V(axis).normalized()
    cyl(p, p + d * length, 0.024, CHROME(), 0.004)
    cyl(p, p + d * 0.02, 0.05, STEEL(), 0.004)
    for i in range(n):
        plate(p + d * (0.05 + i * (t + 0.006)), d, r, t)


def pivot(c, axis=(1, 0, 0), r=0.055, w=0.09, mat=None):
    c, d = V(c), V(axis).normalized()
    cyl(c - d * w / 2, c + d * w / 2, r, mat or DARK(), 0.008)
    for s in (-1, 1):
        cyl(c + d * s * w / 2, c + d * s * (w / 2 + 0.006), r * 0.5, CHROME(), 0.002)


def foot(c, w=0.12, d=0.09):
    box((c[0], c[1], 0.012), (w, d, 0.024), RUBBER(), 0.008)


def tread(c, s, r=None):
    """diamond plate you stand on"""
    M = Matrix.Translation(V(c)) @ (r or Matrix())
    box(c, s, TREADM(), 0.012, r)
    t = min(range(3), key=lambda i: s[i])
    ax = [i for i in range(3) if i != t]
    nx, ny = max(2, int(s[ax[0]] / 0.05)), max(2, int(s[ax[1]] / 0.05))
    for i in range(nx):
        for j in range(ny):
            for side in (1, -1):
                p = [0, 0, 0]
                p[ax[0]] = -s[ax[0]] / 2 + (i + 0.5) * s[ax[0]] / nx
                p[ax[1]] = -s[ax[1]] / 2 + (j + 0.5) * s[ax[1]] / ny
                p[t] = side * s[t] / 2
                k = 0.012 if (i + j) % 2 else -0.012
                q0, q1 = p[:], p[:]
                q0[ax[0]] -= 0.012; q0[ax[1]] -= k
                q1[ax[0]] += 0.012; q1[ax[1]] += k
                cyl(M @ V(q0), M @ V(q1), 0.0035, STEEL(), 0, 8)


def tower(c, w=0.56, d=0.24, h=1.48, face=-1, z=0, n=15, along="x"):
    """selectorized weight stack in its cover: rounded shell, open slot with the stack, rods and the pin.
    face: side of the slot along y (−1 = towards the person); along="y" turns the whole tower by 90°"""
    R = rot(z=90) if along == "y" else Matrix()
    O = Matrix.Translation(V((c[0], c[1], 0)))
    M = O @ R
    P = lambda x, y, zz: M @ V((x, y, zz))
    B = lambda x, y, zz, s, mat, bev=0.012: box(P(x, y, zz), s, mat, bev, R)
    f = FRAME()
    B(-w / 2 + 0.045, 0, h / 2, (0.09, d, h), f, 0.035)
    B(w / 2 - 0.045, 0, h / 2, (0.09, d, h), f, 0.035)
    B(0, 0, h - 0.035, (w, d, 0.07), f, 0.034)
    B(0, 0, h + 0.001, (w - 0.16, d - 0.1, 0.012), DARK(), 0.005)
    B(0, 0, 0.05, (w, d + 0.04, 0.10), DARK(), 0.03)
    B(0, -face * (d / 2 - 0.02), h / 2, (w - 0.12, 0.016, h - 0.1), SMOKE(), 0.004)
    for s in (-1, 1):
        cyl(P(s * (w / 2 - 0.15), 0, 0.1), P(s * (w / 2 - 0.15), 0, h - 0.06), 0.011, CHROME(), 0.001)
    for i in range(n):
        zz = 0.125 + i * 0.036
        B(0, 0, zz, (w - 0.2, d - 0.09, 0.031), IRON(), 0.004)
        B(0.0, face * (d / 2 - 0.044), zz, (0.045, 0.003, 0.010), WHITE(), 0.001)
    top = 0.125 + n * 0.036
    B(0, 0, top, (w - 0.2, d - 0.08, 0.04), STEEL(), 0.006)
    cyl(P(0, 0, top), P(0, 0, h - 0.06), 0.006, CHROME(), 0.001)
    zz = 0.125 + 6 * 0.036
    cyl(P(0.06, face * (d / 2 - 0.05), zz), P(0.06, face * (d / 2 + 0.03), zz), 0.012, WHITE(), 0.004)


# ---------- body supports ----------
def seat(x, y, z, w=0.42, d=0.40, tilt=0, frame=None, t=0.085, post=True):
    pad((x, y, z), (w, d, t), rot(x=tilt))
    f = frame or FRAME()
    if post:
        beam([(x, y, 0.06), (x, y, z - t / 2)], 0.09, 0.07, f)
        cyl((x, y, z * 0.55), (x, y, z - t / 2), 0.028, CHROME())
    box((x, y, z - t / 2 - 0.008), (w * 0.62, d * 0.62, 0.018), DARK(), 0.006, rot(x=tilt))


def back(x, y, z, w=0.34, h=0.66, tilt=10, t=0.085, frame=None, brace=None):
    """back pad centred at x,y,z; tilt leans the top away from the person (+y)"""
    R = rot(x=-tilt)
    pad((x, y, z), (w, t, h), rot(z=180) @ rot(x=tilt))
    p = V((x, y, z)) + R @ V((0, t / 2 + 0.012, 0))
    box(p, (w * 0.55, 0.02, h * 0.7), DARK(), 0.006, R)


# ---------- rendering ----------
def turn(deg):
    M = rot(z=deg)
    for o in list(bpy.data.objects):
        o.matrix_world = M @ o.matrix_world


def bounds():
    """real extent of everything, from the evaluated vertices (bound_box is too wide for curves)"""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    allp = []
    for o in bpy.data.objects:
        if o.type not in ("MESH", "CURVE") or o.hide_render or o.name.startswith("catcher"):
            continue
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        if me and len(me.vertices):
            a = np.empty(len(me.vertices) * 3, dtype=np.float32)
            me.vertices.foreach_get("co", a)
            m = np.array(ev.matrix_world)
            allp.append(a.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3])
        ev.to_mesh_clear()
    p = np.concatenate(allp)
    return V(p.min(0)), V(p.max(0)), p


def _light(name, loc, size, power, target=(0, 0, 0.6), color=(1, 1, 1)):
    l = bpy.data.lights.new(name, "AREA")
    l.shape, l.size, l.energy, l.color = "DISK", size, power, color
    o = bpy.data.objects.new(name, l)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (V(target) - V(loc)).to_track_quat("-Z", "Y").to_euler()


def _scene(w, h, samples, sky):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    c = sc.cycles
    c.device, c.samples, c.use_denoising, c.denoiser = "CPU", samples, True, "OPENIMAGEDENOISE"
    c.use_adaptive_sampling, c.adaptive_threshold = True, 0.03
    c.max_bounces = 6
    sc.render.film_transparent = True
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    wd = bpy.data.worlds.new("w")
    sc.world = wd
    wd.use_nodes = True
    nt = wd.node_tree
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    # overhead softbox dome: bright above, dark at the horizon, so round parts get an edge
    tc, sep, ramp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], bg.inputs[0])
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.16, 0.16, 0.17, 1)
    e[1].position, e[1].color = 0.95, (1, 1, 1, 1)
    bg.inputs[1].default_value = sky
    return sc


def _catcher():
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
    o = bpy.context.object
    o.name = "catcher"
    o.is_shadow_catcher = True


def shoot_top(path, ppm, margin=0.09, samples=48):
    """straight from above, no perspective; returns the footprint in metres (centre is 0,0)"""
    lo, hi, _ = bounds()
    hx, hy = max(-lo.x, hi.x), max(-lo.y, hi.y)
    W, H = 2 * (hx + margin), 2 * (hy + margin)
    k = min(1, 1100 / (max(W, H) * ppm))
    sc = _scene(round(W * ppm * k), round(H * ppm * k), samples, 0.95)
    _catcher()
    # nearly symmetric light, so a machine turned on the map never shows light from a wrong side
    _light("key", (0.0, 1.6, 7), 3.0, 330, (0, 0, 0))
    cam = bpy.data.cameras.new("c")
    cam.type, cam.ortho_scale, cam.clip_end = "ORTHO", max(W, H), 100
    co = bpy.data.objects.new("c", cam)
    sc.collection.objects.link(co)
    co.location = (0, 0, 20)
    sc.camera = co
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return hx, hy, margin


def shoot_side(path, px=640, az=-38, el=24, samples=80):
    """three-quarter portrait from the person's side, framed to fit a square"""
    lo, hi, pts = bounds()
    sc = _scene(px, px, samples, 0.62)
    _catcher()
    c = (lo + hi) / 2
    R = max((hi - lo).length / 2, 0.05)
    a, e = math.radians(az), math.radians(el)
    d = V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam = bpy.data.cameras.new("c")
    cam.lens, cam.sensor_width, cam.clip_end, cam.clip_start = 85, 36, 200, 0.01
    co = bpy.data.objects.new("c", cam)
    sc.collection.objects.link(co)
    rq = (-d).to_track_quat("-Z", "Y")
    co.rotation_euler = rq.to_euler()
    k = R / 1.2
    _light("key", c + V((-2.6, -2.6, 3.4)) * k, 1.8 * k, 260 * k * k, c)
    _light("fill", c + V((3.2, -2.0, 1.6)) * k, 2.4 * k, 70 * k * k, c)
    _light("rim", c + V((1.6, 3.2, 2.8)) * k, 1.6 * k, 230 * k * k, c)
    # exact framing: move the camera until the projected points fill 90% of the square
    tan = 18 / 85
    M = np.array(rq.to_matrix())                      # columns: camera axes in the world
    q0 = pts @ M
    dist, off = R / tan, V((0, 0, 0))
    for _ in range(12):
        q = q0 - np.array(c + off + d * dist) @ M
        xs, ys = q[:, 0] / -q[:, 2] / tan, q[:, 1] / -q[:, 2] / tan
        off += rq @ V((float(xs.min() + xs.max()) / 2, float(ys.min() + ys.max()) / 2, 0)) * dist * tan
        dist *= float(max(np.ptp(xs), np.ptp(ys))) / 2 / 0.93
    co.location = c + off + d * dist
    sc.camera = co
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
