"""render.py OUTDIR sex view what…   what: build:level (0..3 light to heavy, 0..3 untrained to strong), or "mask"
Cycles pictures of the person, transparent, plus the muscle masks (one colour channel per group)."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import scipy.sparse as sp
from mathutils import Vector
import body as B
import mesh as M
import muscles as U

GROUPS = ["chest", "back", "legs", "shoulders", "arms", "core"]
HEIGHT = {"m": 1.86, "f": 1.70}   # metres of the picture; its width is ASPECT times that
ASPECT = 0.40
HEM = {"m": .7789, "f": .6830}    # of the shorts: just below a row of flow.py's grid, so that cloth and skin never share a cell
PX = int(os.environ.get("PX", 1000))
S = int(os.environ.get("S", 96))
SUB = 2


# ---------- dense mesh ----------
def _dense(verts, faces, levels=SUB):
    me = bpy.data.meshes.new("d")
    me.from_pydata([tuple(p) for p in verts], [], faces)
    o = bpy.data.objects.new("d", me)
    bpy.context.collection.objects.link(o)
    m = o.modifiers.new("s", "SUBSURF")
    m.levels = levels
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    d = e.to_mesh()
    P = np.empty(len(d.vertices) * 3); d.vertices.foreach_get("co", P)
    F = np.empty(len(d.loops), int); d.loops.foreach_get("vertex_index", F)
    e.to_mesh_clear()
    bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    return P.reshape(-1, 3), F.reshape(-1, 4)


def compact(group):
    f = M.base()[1][group]
    ids = np.unique([i for q in f for i in q])
    back = {j: i for i, j in enumerate(ids)}
    return ids, [[back[i] for i in q] for q in f]


def normals(P, F):
    a, b, c, d = (P[F[:, i]] for i in range(4))
    n = np.cross(c - a, d - b)
    N = np.zeros_like(P)
    for i in range(4):
        for k in range(3):
            N[:, k] += np.bincount(F[:, i], n[:, k], len(P))
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)


def volume(P, F):
    a, b, c, d = (P[F[:, i]] for i in range(4))
    return ((np.cross(b - a, c - a) * a).sum() + (np.cross(c - a, d - a) * a).sum()) / 6


def smoother(F, n):
    i, j = np.concatenate([F, F[:, [1, 2, 3, 0]]]).ravel(), np.concatenate([F[:, [1, 2, 3, 0]], F]).ravel()
    A = sp.csr_matrix((np.ones(len(i)), (i, j)), (n, n))
    A.data[:] = 1                                   # an edge counts once, however many faces share it
    A = sp.diags(1 / np.maximum(np.diff(A.indptr), 1)) @ A

    def part(w, x):
        """only the rows that move"""
        i = np.flatnonzero(w > 1e-4)
        return i, A[i], w[i] if x.ndim == 1 else w[i][:, None]

    def run(x, k, w=None):
        """k rounds of moving every point towards the mean of its neighbours; w: how much, per point"""
        x = np.array(x, float)
        i, a, w = (slice(None), A, 1) if w is None else part(w, x)
        for _ in range(k):
            x[i] += .6 * w * (a @ x - x[i])
        return x

    def span(x, k, w, n):
        """like run, but points only ever move outwards along n: cloth stretched over a hollow"""
        x = np.array(x, float)
        i, a, w = part(w, x)
        n = n[i]
        for _ in range(k):
            x[i] += n * (w * np.maximum(((a @ x - x[i]) * n).sum(1, keepdims=True), 0))
        return x
    run.span = span
    return run


def sstep(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def inside(curve, x, z):
    """signed distance to a closed curve, positive inside; −1 far away"""
    c = np.array(curve)
    d = np.full(len(x), -1.)
    k = (x > c[:, 0].min() - .03) & (x < c[:, 0].max() + .03) & (z > c[:, 1].min() - .03) & (z < c[:, 1].max() + .03)
    p = np.stack([x[k], z[k]], 1)
    a, b = c, np.roll(c, -1, 0)
    ab = b - a
    best, odd = np.full(len(p), 9.), np.zeros(len(p), int)
    for i in range(len(a)):
        t = np.clip(((p - a[i]) @ ab[i]) / max(ab[i] @ ab[i], 1e-12), 0, 1)
        best = np.minimum(best, np.linalg.norm(p - a[i] - t[:, None] * ab[i], axis=1))
        cr = (a[i, 1] > p[:, 1]) != (b[i, 1] > p[:, 1])
        if cr.any():
            xx = a[i, 0] + (p[:, 1] - a[i, 1]) / np.where(ab[i, 1] == 0, 1e-12, ab[i, 1]) * ab[i, 0]
            odd += cr & (p[:, 0] < xx)
    d[k] = np.where(odd % 2 == 1, best, -best)
    return d


def along(line, x, z, reach=.03):
    """distance to an open line and how far along it the nearest point lies, 0..1; 1 far away"""
    c = np.array(line)
    d, at = np.full(len(x), 1.), np.zeros(len(x))
    k = (x > c[:, 0].min() - reach) & (x < c[:, 0].max() + reach) & (z > c[:, 1].min() - reach) & (z < c[:, 1].max() + reach)
    p = np.stack([x[k], z[k]], 1)
    best, pos = np.full(len(p), 1.), np.zeros(len(p))
    for i in range(len(c) - 1):
        ab = c[i + 1] - c[i]
        t = np.clip(((p - c[i]) @ ab) / max(ab @ ab, 1e-12), 0, 1)
        r = np.linalg.norm(p - c[i] - t[:, None] * ab, axis=1)
        n = r < best
        best[n], pos[n] = r[n], (i + t[n]) / (len(c) - 1)
    d[k], at[k] = best, pos
    return d, at


class Fields:
    """everything drawn on the reference man, kept per dense vertex: valid for both sexes and every level"""
    def __init__(self):
        self.ids, self.faces = compact("body")
        P, self.F = _dense(M.blender(B.drawn("m"))[self.ids], self.faces)
        N = normals(P, self.F)
        self.P, self.n = P, len(P)
        self.run = smoother(self.F, self.n)
        x, z = np.abs(P[:, 0]), P[:, 2]
        front, back = sstep(-N[:, 1], -.10, .30), sstep(N[:, 1], -.10, .30)
        self.bulge, self.cut = np.zeros(self.n), np.zeros(self.n)
        self.group = {g: np.full(self.n, -.05) for g in GROUPS}
        self.pec, self.under = np.zeros(self.n), np.zeros(self.n)
        b = M.blender(B.drawn("f"))
        q = np.array([k for k in M.base()[1]["body"] if len(k) == 4])
        a = np.linalg.norm(np.cross(b[q[:, 2]] - b[q[:, 0]], b[q[:, 3]] - b[q[:, 1]]), axis=1)
        self.area = sum(np.bincount(q[:, i], a, len(b)) for i in range(4))   # of her body, per coarse vertex
        self.fine = np.zeros(self.n)
        for w, side in ((front, "front"), (back, "back")):
            for pts, deep, wide in U.LINES[side]:
                d, t = along(U.path(pts), x, z)
                self.fine = np.maximum(self.fine, deep / 1000 * np.exp(-(d / (wide / 2000)) ** 2) * np.sqrt(np.clip(4 * t * (1 - t), 0, 1)) * w)
        for w, T in ((front, U.FRONT), (back, U.BACK)):
            for name, (g, h, soft, pts) in T.items():
                d = inside(U.curve(pts), x, z)
                t = np.clip(d / soft, 0, 1)
                b = h / 1000 * np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1)) * w
                if name == "pec":
                    self.pec = b
                if T is U.BACK and g == "legs" and name[:3] in ("glu", "ham"):      # shows through the shorts
                    self.under = np.maximum(self.under, b)
                self.bulge = np.maximum(self.bulge, b)
                self.cut = np.maximum(self.cut, np.exp(-(d / .0042) ** 2) * w * min(1, h / 5) * (U.SOFT_EDGE.get(name, 1) if T is U.BACK else 1))
                if g:
                    self.group[g] = np.maximum(self.group[g], np.where(w > .35, np.maximum(d, -.05), -.05))
        _, names, W = M.rig()
        sel = lambda pre: _dense_attr(self, W[self.ids][:, [i for i, b in enumerate(names) if b.startswith(pre)]].sum(1))
        self.head = sel(("head", "jaw", "neck03", "oculi", "orbicul", "oris", "levator", "risor", "special", "tempor", "tongue", "eye"))
        self.hand = sel(("wrist", "finger", "metacarpal", "toe", "foot"))
        self.arm = sel(("upperarm", "lowerarm", "wrist", "finger", "metacarpal"))
        self.bulge = self.run(self.bulge, 4) * (1 - self.head) * (1 - self.hand)
        self.cut = self.run(self.cut, 2) * (1 - self.head) * (1 - self.hand)
        self.fine = self.run(self.fine, 2) * (1 - self.head) * (1 - self.hand)
        self.pec, self.under = self.run(self.pec, 5), self.run(self.under, 40)
        self.loin = np.exp(-(x / .075) ** 4 - ((z - 1.10) / .10) ** 4) * back      # her lower back is a short strip between top and shorts: soft there


def _dense_attr(f, a):
    P, _ = _dense(np.stack([a, a * 0, a * 0], 1), f.faces, SUB)
    return np.clip(P[:, 0], 0, 1)


DEF = {"m": (.12, 1.45), "f": (.10, .90)}      # height of the muscles, untrained and strong
CUT = {"m": .0028, "f": .0017}                # depth of the lines between them, metres


def crisp(sex, b):
    """how far the muscles show: more on a lean body, less under fat"""
    return {"m": (1.15, 1, .68, .36), "f": (1, .82, .55, .30)}[sex][b]


def person(f, sex, v, b):
    P, _ = _dense(M.blender(B.person(sex, v, b))[f.ids], f.faces)
    # the elbow fold of the pose, smoothed away
    z, x = f.P[:, 2], np.abs(f.P[:, 0])
    P = f.run(P, 12, np.exp(-((z - 1.18) / .022) ** 2) * (f.arm > .5))
    N = normals(P, f.F)
    k = (DEF[sex][0] + (DEF[sex][1] - DEF[sex][0]) * v) * crisp(sex, b)
    u = f.bulge if sex == "m" else np.maximum(f.bulge - f.pec, 0) * (1 - .65 * f.loin)
    c = (f.cut * (1 if sex == "m" else 1 - f.loin) * CUT[sex] + f.fine * CUT[sex] / .0028) * sstep(v, .3, 1) * crisp(sex, b)
    f.flesh = volume(P + N * (u * k - c)[:, None], f.F) - volume(P, f.F)      # what the drawn muscles add, cubic metres
    return P + N * (u * k - c)[:, None], N


# ---------- blender scene ----------
def reset(w, h):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.render.film_transparent = True
    s.render.resolution_x, s.render.resolution_y = w, h
    s.view_settings.view_transform = "AgX" if os.environ.get("AGX") else "Standard"
    s.render.image_settings.color_mode = "RGBA"
    s.world = bpy.data.worlds.new("w")
    s.world.use_nodes = True
    s.world.node_tree.nodes["Background"].inputs[0].default_value = (.055, .055, .058, 1)
    return s


def obj(name, P, F, mat, attrs=None, solid=None):
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(P)); me.vertices.foreach_set("co", np.asarray(P, np.float32).ravel())
    me.loops.add(F.size); me.loops.foreach_set("vertex_index", np.asarray(F, np.int32).ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32))
    me.update(calc_edges=True)
    for k, a in (attrs or {}).items():
        me.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", np.asarray(a, float))
    me.materials.append(mat)
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    return o


class Mat:
    def __init__(self, name):
        self.m = bpy.data.materials.new(name)
        self.m.use_nodes = True
        self.t = self.m.node_tree
        self.b = self.t.nodes["Principled BSDF"]
        self.out = self.t.nodes["Material Output"]

    def node(self, kind, **kw):
        n = self.t.nodes.new(kind)
        for k, v in kw.items():
            setattr(n, k, v)
        return n

    def link(self, a, b):
        self.t.links.new(a, b)

    def attr(self, name):
        return self.node("ShaderNodeAttribute", attribute_name=name).outputs["Fac"]

    def math(self, op, a, b=0.0, c=0.0, clamp=False):
        n = self.node("ShaderNodeMath", operation=op, use_clamp=clamp)
        for i, x in enumerate((a, b, c)):
            if isinstance(x, (int, float)):
                n.inputs[i].default_value = x
            else:
                self.link(x, n.inputs[i])
        return n.outputs[0]

    def mix(self, fac, a, b):
        n = self.node("ShaderNodeMix", data_type="RGBA")
        for i, x in ((0, fac), (6, a), (7, b)):
            if hasattr(x, "links"):
                self.link(x, n.inputs[i])
            else:
                n.inputs[i].default_value = (*x, 1) if isinstance(x, tuple) else x
        return n.outputs[2]

    def noise(self, scale, detail=3, vec=None):
        n = self.node("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        c = self.node("ShaderNodeTexCoord").outputs["Object"]
        self.link(vec or c, n.inputs["Vector"])
        return n.outputs["Fac"]

    def bump(self, h, strength, dist):
        n = self.node("ShaderNodeBump")
        n.inputs["Strength"].default_value = strength
        n.inputs["Distance"].default_value = dist
        self.link(h, n.inputs["Height"])
        self.link(n.outputs[0], self.b.inputs["Normal"])

    def cut(self, name):
        """transparent where the attribute is below 0: a clean edge between vertices"""
        mix, tr = self.node("ShaderNodeMixShader"), self.node("ShaderNodeBsdfTransparent")
        self.link(self.math("GREATER_THAN", self.attr(name), 0.0), mix.inputs[0])
        self.link(tr.outputs[0], mix.inputs[1])
        self.link(self.b.outputs[0], mix.inputs[2])
        self.link(mix.outputs[0], self.out.inputs["Surface"])


def skin():
    m = Mat("skin")
    lo, hi = (.215, .196, .182), (.262, .240, .223)
    c = m.mix(m.noise(9, 4), lo, hi)
    c = m.mix(m.math("MULTIPLY", m.attr("groove"), .50), c, (.080, .068, .062))
    c = m.mix(m.math("MULTIPLY", m.attr("lips"), .55), c, (.130, .085, .078))
    c = m.mix(m.math("MULTIPLY", m.attr("beard"), .45), c, (.050, .046, .044))
    c = m.mix(m.math("MULTIPLY", m.attr("scalp"), .85), c, (.028, .024, .022))
    c = m.mix(m.math("MULTIPLY", m.attr("brow"), .92), c, (.016, .014, .013))
    m.link(c, m.b.inputs["Base Color"])
    m.b.inputs["Roughness"].default_value = .46
    m.b.inputs["Specular IOR Level"].default_value = .42
    m.b.inputs["Subsurface Weight"].default_value = .10
    m.b.inputs["Subsurface Radius"].default_value = (.012, .007, .005)
    m.b.inputs["Subsurface Scale"].default_value = 1
    m.bump(m.noise(420, 3), .10, .0012)
    m.cut("bare")
    return m.m


def cloth(cut, band=None, knit=None):
    m = Mat("cloth")
    c = m.mix(m.noise(7, 3), (.030, .030, .032), (.040, .040, .042))
    if knit:
        c = m.mix(m.math("MULTIPLY", m.attr(knit), float(os.environ.get("KNIT", .6))), c, (.085, .084, .086))
    if band:
        c = m.mix(m.math("LESS_THAN", m.attr(band), .022), c, (.105, .105, .108))
    m.link(c, m.b.inputs["Base Color"])
    m.b.inputs["Roughness"].default_value = .78
    m.b.inputs["Sheen Weight"].default_value = .35
    m.bump(m.noise(38, 4), .35, .006)
    m.cut(cut)
    return m.m


def light(name, loc, size, power, target):
    l = bpy.data.lights.new(name, "AREA")
    l.energy, l.size = power * float(os.environ.get("LUX", .72)), size
    o = bpy.data.objects.new(name, l)
    bpy.context.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def studio(s, sex, view):
    """hard light from above models the muscles, two rims lift the outline off the black card"""
    H = HEIGHT[sex]
    g = -1 if view == "front" else 1
    c = (0, 0, H * .58)
    light("key", (g * 1.0, g * 1.9, H * 1.85), .7, 165, c)
    light("fill", (-g * 2.6, g * 3.2, H * .75), 2.2, 20, c)
    light("rimL", (2.0, -g * 1.6, H * .95), 1.0, 62, c)
    light("rimR", (-2.0, -g * 1.6, H * .95), 1.0, 62, c)
    light("legs", (g * .3, g * 3.2, H * .45), 1.4, 20, (0, 0, .35))
    cam = bpy.data.cameras.new("c")
    cam.type, cam.sensor_fit, cam.ortho_scale = "ORTHO", "VERTICAL", H
    o = bpy.data.objects.new("c", cam)
    bpy.context.collection.objects.link(o)
    o.location = (0, g * 8, H / 2 - .02)
    o.rotation_euler = (math.pi / 2, 0, 0 if g < 0 else math.pi)
    s.camera = o


# ---------- clothes, face, hair ----------
def wear(f, sex, P, v, build):
    """shorts, and a sports top for the woman: the skin pushed out and smoothed, to be cut along clean lines.
    One dict per piece: Q its points, cut positive where there is cloth; the shorts also have top (how far below the waistband's edge) and
    hem (how far above the hem), by which flow.py finds these edges in every picture"""
    z, x, y = f.P[:, 2], np.abs(f.P[:, 0]), f.P[:, 1]
    noarm = (.30 - f.arm) * .08
    more = max(0, build - B.MID[0])
    waist = 1.035 + .02 * sstep(y, -.05, .12) - .014 * more * sstep(-y, -.02, .08)      # the band slips under a belly
    hem = P[:, 2] - HEM[sex]
    if sex == "f":                       # straight lines on her own body
        waist = .945 + .012 * sstep(y, -.05, .12)
        z = P[:, 2]
    top = waist - z
    cut = np.minimum(np.minimum(top, hem), noarm)
    w = sstep(cut, -.03, -.01) * (.12 + .88 * sstep(top, .0, .055))                      # the band lies close to the skin
    Q = f.run(P, 40 + 40 * more if sex == "m" else 40 + 50 * more, w)
    Q = f.run(Q, 70, w * np.exp(-(x / .034) ** 4) * sstep(y, .02, .06) * sstep(f.P[:, 2], .86, .90))   # the cloth spans the middle of the seat
    N = normals(Q, f.F)
    Q = f.run.span(Q, 220 + 250 * more, w * sstep(-y, -.02, .04) * np.exp(-((f.P[:, 2] - .905) / .085) ** 4), f.run(N, 30))   # and the hollows in front, from the belly to the thighs
    Q = f.run.span(Q, 200 * more, w * sstep(y, -.02, .04) * np.exp(-((f.P[:, 2] - .87) / .080) ** 4), f.run(N, 30))
    Q = f.run(Q, 30, w * sstep(-y, -.02, .04) * np.exp(-(x / .10) ** 4) * np.exp(-((f.P[:, 2] - .895) / .070) ** 4))
    N = normals(Q, f.F)
    Q = Q + N * f.run(1.3 * np.maximum(((P - Q) * N).sum(1), 0) * w, 14)[:, None]      # the cloth lies over the muscles, not between them
    if sex == "m":
        out = .005 + .015 * sstep(top, .04, .24) * sstep(x, .035, .10)
        out = out + .0035 * np.sin(x * 95 + z * 30) * sstep(top, .10, .24) * sstep(x, .04, .09)
    else:
        out = .004 + .0022 * more * sstep(top, .0, .05)
    out = out + f.under * (.35 + (1.25 if sex == "m" else .95) * v) * crisp(sex, build)   # training shorts: seat and hamstrings show as muscles, more with strength
    worn = [dict(name="shorts", Q=Q + N * (out * np.ones(f.n))[:, None], cut=cut, band=top, knit=sstep(f.under, .0004, .0022), top=top, hem=hem)]
    if sex == "f":
        z = f.P[:, 2]
        front, rear = sstep(-y, -.06, .02), sstep(y, -.06, .02)
        neck = 1.56 - .200 * np.exp(-(x / .078) ** 4) * front - .170 * np.exp(-(x / .072) ** 4) * rear
        side = .172 - .036 * sstep(z, 1.29, 1.36) - .020 * sstep(z, 1.40, 1.48)
        cut = f.run(np.minimum(np.minimum(z - 1.228, neck - z), (side - x) * .9), 4)
        w = sstep(cut, -.03, -.005)
        # the fabric spans the chest instead of following it: smoothed on the coarse mesh first
        b, m = B.person(sex, v, build), M.blender(B.drawn("m"))
        front = np.flatnonzero((m[:, 1] < -.05) & (np.abs(m[:, 0]) < .20) & (np.abs(m[:, 2] - 1.315) < .16) & (np.arange(len(m)) < 13380))
        q = M.blender(b)[front]
        ar = f.area[front]
        g = np.exp(-((q[:, None, 0] - q[None, :, 0]) ** 2 + (q[:, None, 2] - q[None, :, 2]) ** 2) / (2 * .027 ** 2)) * ar[None]
        ww = np.exp(-((np.abs(m[front, 0]) - .080) / .080) ** 4 - ((m[front, 2] - 1.310) / .070) ** 4)
        b = b.copy()
        b[front, 2] += -10 * ww * ((g @ q[:, 1]) / g.sum(1) - q[:, 1] - .004)
        Q = f.run(_dense(M.blender(b)[f.ids], f.faces)[0], 30, w)
        worn.append(dict(name="top", Q=Q + normals(Q, f.F) * .0065, cut=cut, band=z - 1.228))
    return worn


def clothes(f, sex, P, v, build):
    """puts them on; returns where the skin stays bare (positive)"""
    cover = -1
    for c in wear(f, sex, P, v, build):
        obj(c["name"], c["Q"], f.F[(c["cut"] > -.03)[f.F].all(1)], cloth("cut", "band", "knit" if "knit" in c else None), {k: c[k] for k in ("cut", "band", "knit") if k in c})
        cover = np.maximum(cover, c["cut"])
    return .004 - cover


# drawn on the reference man's head: hairline and beard from the side (y, z), brow and lips from the front (x, z)
SCALP = [(-.17, 1.738), (-.145, 1.738), (-.115, 1.722), (-.094, 1.700), (-.084, 1.672), (-.075, 1.648), (-.064, 1.652), (-.062, 1.672), (-.045, 1.680),
         (-.030, 1.668), (-.022, 1.640), (-.012, 1.612), (.01, 1.594), (.05, 1.590), (.10, 1.60), (.10, 1.83), (-.17, 1.83)]
BEARD = [(-.083, 1.650), (-.095, 1.62), (-.125, 1.606), (-.17, 1.612), (-.17, 1.550), (-.11, 1.542), (-.085, 1.555), (-.069, 1.585), (-.067, 1.648)]
BROW = [(.011, 1.6735), (.014, 1.6800), (.030, 1.6845), (.045, 1.6835), (.056, 1.6760), (.045, 1.6790), (.030, 1.6790), (.017, 1.6735)]
LIPS = [(-.004, 1.5980), (.006, 1.6000), (.014, 1.5975), (.0245, 1.5920), (.014, 1.5830), (.006, 1.5790), (-.004, 1.5785)]


def eyes(sex, v, b):
    P = M.blender(B.person(sex, v, b))
    for g in ("helper-l-eye", "helper-r-eye"):
        ids, faces = compact(g)
        Q = P[ids]
        c = Q.mean(0)
        m = Mat("eye")
        a = m.attr("fwd")
        col = m.mix(m.math("GREATER_THAN", a, .885), (.42, .41, .40), (.040, .033, .029))
        col = m.mix(m.math("GREATER_THAN", a, .978), col, (.004, .004, .004))
        m.link(col, m.b.inputs["Base Color"])
        m.b.inputs["Roughness"].default_value = .08
        D, F = _dense(Q, faces, 2)
        d = D - c
        obj("eye", D, F, m.m, {"fwd": -d[:, 1] / np.maximum(np.linalg.norm(d, axis=1), 1e-9)})


def face_attrs(f, sex):
    x, y, z = np.abs(f.P[:, 0]), f.P[:, 1], f.P[:, 2]
    on = f.head > .3
    front = on & (y < -.10)
    f.scalp = np.where(on, inside(SCALP, y, z), -1)
    lips = np.where(front, inside(U.curve(LIPS), x, z), -1)
    beard = np.where(on, inside(BEARD, y, z), -1)
    return {"brow": sstep(np.where(front, inside(U.curve(BROW), x, z), -1), -.0010, .0016 if sex == "m" else .0024),
            "lips": sstep(lips, -.0005, .0015),
            "beard": sstep(beard, -.004, .012) * (lips < 0) * (sex == "m"),
            "scalp": sstep(f.scalp, -.001, .008)}


def hair(f, sex, P, N, rng):
    """strands of real hair: a short crop with a longer top for the man, hair drawn back into a tail for the woman"""
    from mathutils.kdtree import KDTree
    F = f.F[(f.scalp > -.001)[f.F].all(1)]
    A = np.linalg.norm(np.cross(P[F[:, 2]] - P[F[:, 0]], P[F[:, 3]] - P[F[:, 1]]), axis=1)
    n = 42000 if sex == "m" else 30000
    q = F[rng.choice(len(F), n, p=A / A.sum())]
    u, w = rng.random((2, n, 1))
    bil = lambda a: (a[q[:, 0]] * (1 - u) + a[q[:, 1]] * u) * (1 - w) + (a[q[:, 3]] * (1 - u) + a[q[:, 2]] * u) * w
    root, nn = bil(P), bil(N)
    nn /= np.linalg.norm(nn, axis=1, keepdims=True)
    ref, edge = bil(f.P), bil(f.scalp[:, None])[:, 0]
    if sex == "m":
        k = 7
        up = sstep(ref[:, 2], 1.700, 1.745)[:, None]                       # 0 sides and nape, 1 top
        fade = sstep(ref[:, 2], 1.60, 1.70)[:, None]
        L = (.0025 + .006 * fade + .017 * up) * rng.uniform(.75, 1.1, (n, 1)) * sstep(edge, -.002, .012)[:, None] ** .5
        comb = np.array([[.35, .75, .10]]) * up + np.array([[0, .35, -1.]]) * (1 - up)
        comb = comb - nn * (comb * nn).sum(1, keepdims=True)
        comb += rng.normal(0, .16, (n, 3))
        t = np.linspace(0, 1, k)[None, :, None]
        X = root[:, None] + L[:, None] * (nn[:, None] * (t * .75 - .28 * t ** 2) + comb[:, None] * (.25 * t + .75 * t ** 2))
        rad = .00016
    else:
        k = 14
        zs, ys = P[f.scalp > 0][:, 2], P[f.scalp > 0][:, 1]
        knot = np.array([0, ys.max() + .012, zs.max() - .050])
        kd = KDTree(int((f.head > .3).sum()))
        idx = np.flatnonzero(f.head > .3)
        for i in idx:
            kd.insert(P[i], int(i))
        kd.balance()
        X = np.zeros((n, k, 3))
        tail = rng.random(n) < .45
        lift = rng.uniform(.002, .011, n)
        off = rng.normal(0, .0048, (n, 3))
        for i in range(n):
            for j in range(k):
                if j < 9:
                    t = j / 8
                    p = root[i] * (1 - t) + (knot + off[i] * .7) * t
                    c, m, _ = kd.find(p)
                    c = np.array(c)
                    d = lift[i] * min(1, t * 5 + .1)
                    p2 = c + N[m] * d
                    s = sstep(t, .72, 1.0)
                    X[i, j] = p2 * (1 - s) + p * s
                elif tail[i]:
                    t = (j - 8) / 5
                    X[i, j] = knot + off[i] * (1.2 + .8 * np.sin(t * 2.2) - .9 * t ** 3) + np.array([0, .030 * np.sin(t * 2.2), .012 * np.sin(t * 3) - .165 * t ** 1.25])
                else:
                    a = (j - 8) / 5 * 5 + i
                    X[i, j] = knot + off[i] + .013 * np.array([np.cos(a), .3 * np.sin(a * 2), np.sin(a)])
        rad = .00021
    hc = bpy.data.hair_curves.new("hair")
    hc.add_curves([k] * n)
    hc.points.foreach_set("position", X.astype(np.float32).ravel())
    r = np.tile(np.linspace(1, .45, k) * rad, n) * (1.15 if sex == "f" else 1)
    hc.points.foreach_set("radius", r.astype(np.float32))
    o = bpy.data.objects.new("hair", hc)
    bpy.context.collection.objects.link(o)
    m = Mat("hair")
    info = m.node("ShaderNodeHairInfo").outputs["Random"]
    m.link(m.mix(info, (.013, .011, .010), (.034, .028, .025)) if sex == "m" else m.mix(info, (.022, .017, .014), (.060, .047, .039)), m.b.inputs["Base Color"])
    m.b.inputs["Roughness"].default_value = .42
    m.b.inputs["Specular IOR Level"].default_value = .35
    hc.materials.append(m.m)


def groove(f):
    """thin dark line in the furrows between muscles: how far the bulge falls below its surroundings"""
    g = f.run(f.bulge, 14) - f.bulge
    return np.clip(g / .0016, 0, 1) * (1 - f.head) * (1 - f.hand)


def masks(f, sex, view, b, v, path):
    """three pictures with the muscle groups in R, G, B and head, hands, feet (R) and cloth (G) in the last; clothes and hair cover them, except that the woman's top counts as chest and the seat shows through the shorts"""
    for part in (0, 1, 2):
        s = reset(round(PX * ASPECT), PX)
        s.world.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)
        s.view_settings.view_transform = "Raw"
        P, N = person(f, sex, v, b)
        a = face_attrs(f, sex)
        a["bare"] = clothes(f, sex, P, v, b)
        obj("skin", P, f.F, skin(), a)
        hair(f, sex, P, N, np.random.default_rng(3))
        gs = GROUPS[part * 3:part * 3 + 3] or ["rest"]
        for o in list(bpy.data.objects):
            m = Mat("mask")
            e = m.node("ShaderNodeEmission")
            m.link(e.outputs[0], m.out.inputs["Surface"])
            e.inputs[0].default_value = (0, 0, 0, 1)
            on = o.name == "skin" or (o.name == "top" and part == 0) or (o.name == "shorts" and part == 0 and view == "back")
            if on:
                c = m.node("ShaderNodeCombineColor")
                for i, g in enumerate(gs):
                    if (o.name, g) in (("top", "back"), ("top", "legs"), ("shorts", "chest"), ("shorts", "back")):
                        continue
                    a = (np.maximum(f.head, f.hand) - .5) * .02 if g == "rest" else f.under if o.name == "shorts" else f.group[g]
                    o.data.attributes.new("g_" + g, "FLOAT", "POINT").data.foreach_set("value", a)
                    k, wide = 700, {"legs": 3.2, "back": 1.6 if sex == "m" else 5}.get(g, 1.0)      # the muscles a little wider, so that they meet
                    if o.name == "shorts":               # through the cloth only a soft glow of the seat and the hamstrings
                        k, wide = 420, -.25
                    m.link(m.math("MULTIPLY_ADD", m.attr("g_" + g), k, wide, clamp=True), c.inputs[i])
                m.link(c.outputs[0], e.inputs[0])
            elif part == 2 and o.name in ("top", "shorts"):
                e.inputs[0].default_value = (0, 1, 0, 1)
            if o.name != "hair":
                mix, tr = m.node("ShaderNodeMixShader"), m.node("ShaderNodeBsdfTransparent")
                m.link(m.math("GREATER_THAN", m.attr("bare" if o.name == "skin" else "cut"), 0.0), mix.inputs[0])
                m.link(tr.outputs[0], mix.inputs[1]); m.link(e.outputs[0], mix.inputs[2])
                m.link(mix.outputs[0], m.out.inputs["Surface"])
            o.data.materials.clear()
            o.data.materials.append(m.m)
        studio(s, sex, view)
        for l in [o for o in bpy.data.objects if o.type == "LIGHT"]:
            bpy.data.objects.remove(l)
        s.cycles.samples = 24
        s.cycles.use_denoising = False
        s.render.filepath = f"{path}{part}.png"
        bpy.ops.render.render(write_still=True)


def picture(f, sex, view, b, v, path):
    W = round(PX * ASPECT)
    s = reset(W, PX)
    P, N = person(f, sex, v, b)
    a = face_attrs(f, sex)
    a["groove"] = groove(f) * (.35 + .65 * v) * (1 if sex == "m" else .7 * (1 - f.loin)) * min(1, crisp(sex, b))
    a["bare"] = clothes(f, sex, P, v, b)
    obj("skin", P, f.F, skin(), a)
    eyes(sex, v, b)
    hair(f, sex, P, N, np.random.default_rng(3))
    studio(s, sex, view)
    s.cycles.samples = S
    s.cycles.use_denoising = True
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    out, sex, view = sys.argv[1:4]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    f = Fields()
    for w in sys.argv[4:]:
        if w == "mask":
            masks(f, sex, view, B.MID[0], B.MID[1], f"{out}/{sex}-{view}-mask")
        else:
            b, i = map(int, w.split(":"))
            picture(f, sex, view, b, i / (B.LEVELS - 1), f"{out}/{sex}-{view}-{b}-{i}.png")
