"""The people of the app: a body mesh from the CC0 MakeHuman assets, shaped for a strength level.
MH = folder makehuman/data of https://github.com/makehumancommunity/makehuman (a8bc2d54)."""
import json, os
from functools import lru_cache
import numpy as np

MH = os.environ.get("MH") or os.path.expanduser("~/makehuman/makehuman/data")


@lru_cache(None)
def base():
    v, groups, g = [], {}, None
    for l in open(f"{MH}/3dobjs/base.obj"):
        if l.startswith("v "):
            v.append([float(x) for x in l.split()[1:4]])
        elif l.startswith("g "):
            g = groups.setdefault(l[2:].strip(), [])
        elif l.startswith("f "):
            q = [int(x.split("/")[0]) - 1 for x in l.split()[1:]]
            g.append(q[:3] if len(q) == 4 and q[3] == q[0] else q)
    return np.array(v), groups


@lru_cache(None)
def target(name):
    n = len(base()[0])
    d = np.zeros((n, 3))
    for l in open(f"{MH}/targets/{name}.target"):
        if l[0] in "#\n":
            continue
        i, x, y, z = l.split()
        d[int(i)] = float(x), float(y), float(z)
    return d


def tri(x):
    """min / average / max weights for a slider 0..1"""
    return {"min": max(0, 1 - 2 * x), "average": 1 - abs(2 * x - 1), "max": max(0, 2 * x - 1)}


def morph(sex, muscle, weight, extra=(), height=0.0, ideal=0.8):
    s = "male" if sex == "m" else "female"
    v = base()[0].copy()
    for r in ("caucasian", "african", "asian"):
        v += target(f"macrodetails/{r}-{s}-young") * {"caucasian": .5, "african": .25, "asian": .25}[r]
    for m, a in tri(muscle).items():
        for w, b in tri(weight).items():
            if a * b == 0:
                continue
            c = f"{s}-young-{m}muscle-{w}weight"
            v += target(f"macrodetails/universal-{c}") * a * b
            if height:
                v += target(f"macrodetails/height/{c}-{'max' if height > 0 else 'min'}height") * abs(height) * a * b
            v += target(f"macrodetails/proportions/{c}-idealproportions") * ideal * a * b
            if sex == "f":
                v += target(f"breast/{c}-mincup-maxfirmness") * .35 * a * b
    for name, k in extra:
        for n in ([name.replace("#", "l"), name.replace("#", "r")] if "#" in name else [name]):
            v += target(n) * k
    return v


@lru_cache(None)
def rig():
    s = json.load(open(f"{MH}/rigs/default.mhskel"))
    w = json.load(open(f"{MH}/rigs/default_weights.mhw"))["weights"]
    names, done = [], set()

    def add(b):
        if b in done:
            return
        p = s["bones"][b]["parent"]
        if p:
            add(p)
        done.add(b)
        names.append(b)
    for b in s["bones"]:
        add(b)
    W = np.zeros((len(base()[0]), len(names)))
    for j, b in enumerate(names):
        for i, x in w.get(b, []):
            W[i, j] = x
    W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
    return s, names, W


def joints(v):
    s, names, _ = rig()
    q = lambda j: v[s["joints"][j]].mean(0)
    return np.array([q(s["bones"][b]["head"]) for b in names]), np.array([q(s["bones"][b]["tail"]) for b in names])


def lock(v, ref):
    """keep the skeleton of `ref`: only the flesh around the bones changes with the level, so the levels overlay"""
    _, names, W = rig()
    h0, t0 = joints(ref)
    h1, t1 = joints(v)
    out = v.copy()
    for j in range(len(names)):
        k = W[:, j] > 0
        if not k.any():
            continue
        a = t1[j] - h1[j]
        t = np.clip(((v[k] - h1[j]) @ a) / max(a @ a, 1e-9), 0, 1)[:, None]
        out[k] += W[k, j][:, None] * ((h0[j] - h1[j]) * (1 - t) + (t0[j] - t1[j]) * t)
    return out


def R(axis, deg):
    a = np.radians(deg)
    x, y, z = np.array(axis, float) / np.linalg.norm(axis)
    K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K


def pose(v, rots):
    """linear blend skinning; rots: bone (without .L/.R) -> [(axis or "twist", degrees), ...] in the frame of the picture,
    applied in turn after the parents; "twist" turns about the bone itself. Given for the left side, mirrored for the right"""
    s, names, W = rig()
    h, t = joints(v)
    M = {}
    out = np.zeros_like(v)
    F = np.diag([-1., 1, 1])
    for j, b in enumerate(names):
        p = s["bones"][b]["parent"]
        A = M[p] if p else (np.eye(3), np.zeros(3))
        right = b.endswith(".R")
        c = A[0] @ h[j] + A[1]
        for ax, deg in rots.get(b[:-2] if b.endswith((".L", ".R")) else b, ()):
            if isinstance(ax, str):
                ax = A[0] @ (t[j] - h[j])
                r = R(ax, -deg if right else deg)
            else:
                r = R(ax, deg)
                if right:
                    r = F @ r @ F
            A = (r @ A[0], r @ A[1] + c - r @ c)
        M[b] = A
        k = W[:, j] > 0
        out[k] += W[k, j][:, None] * (v[k] @ A[0].T + A[1])
    k = W.sum(1) == 0
    out[k] = v[k]
    return out


@lru_cache(None)
def adjacency():
    """edges of the body mesh, for smoothing"""
    e = set()
    for q in base()[1]["body"]:
        for a, b in zip(q, q[1:] + q[:1]):
            e.add((min(a, b), max(a, b)))
    return np.array(sorted(e))


def smooth(v, n, w=1.0):
    """n rounds of averaging with the neighbours; w: how much per vertex"""
    e = adjacency()
    N = len(v)
    d = np.bincount(e.ravel(), minlength=N).astype(float)
    for _ in range(n):
        s = np.stack([np.bincount(e[:, 0], v[e[:, 1], c], N) + np.bincount(e[:, 1], v[e[:, 0], c], N) for c in range(3)], 1)
        k = d > 0
        v = v.copy()
        a = .5 * (w if np.isscalar(w) else w[k][:, None])
        v[k] = (1 - a) * v[k] + a * s[k] / d[k][:, None]
    return v


DENSITY = 1000     # kg per cubic metre of a living body, air in the lungs included


@lru_cache(None)
def triangles():
    return np.array([t for q in base()[1]["body"] for t in ([q[:3]] + ([[q[0], q[2], q[3]]] if len(q) == 4 else []))])


def volume(v):
    """cubic metres of the body mesh"""
    a, b, c = (v[triangles()[:, i]] for i in range(3))
    return abs(np.einsum("ij,ij->i", a, np.cross(b, c)).sum()) / 6000


def normals(v):
    """per vertex, outward, longer where the faces are larger"""
    T = triangles()
    n = np.cross(v[T[:, 1]] - v[T[:, 0]], v[T[:, 2]] - v[T[:, 0]])
    N = np.stack([sum(np.bincount(T[:, i], n[:, k], len(v)) for i in range(3)) for k in range(3)], 1)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)


def blender(v):
    """MakeHuman decimetres, y up, front +z -> metres, z up, front −y"""
    return np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1) / 10
