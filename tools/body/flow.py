"""flow.py RENDERDIR (after build.py): where every point of the body is in each picture -> body/<sex>-<view>-shift.webp,
and the table FIG_KG of index.html (printed): kilograms per cubic metre of body height, per build and strength level.

All pictures of one side are bent from one body in the middle (body.MID). For every fourth pixel of that body's picture this
says how far to the right (red) and down (green) the same spot of skin or cloth lies in the picture of build b and level v, in steps
of 1/STEP pixel of the 400 × 1000 picture, 128 is none. Blue marks the cells with something to see. One tile per picture: builds from
left to right, levels from top to bottom."""
import os, sys
from multiprocessing import get_context
import numpy as np
from PIL import Image
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
PATH = list(sys.path)
import body as B
import mesh as M
import render as R

SRC = sys.argv[1] if len(sys.argv) > 1 else "."
DST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../body")
W, H, K = 400, 1000, 4
STEP = 3
NODES = [(i / (B.LEVELS - 1), b) for i in range(B.LEVELS) for b in range(4)]
BODY = 13380


def fields():
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return R.Fields()


def surface(f, sex, v, b):
    """the dressed body from outside, the heights below the waistband and above the hem, and the weight"""
    P, _ = R.person(f, sex, v, b)
    p = B.build(sex, v, b)
    kg = (M.volume(p) + f.flesh) * M.DENSITY / (np.ptp(p[:BODY, 1]) / 10) ** 3
    top = hem = None
    for c in R.wear(f, sex, P, v, b):
        P = np.where((c["cut"] > 0)[:, None], c["Q"], P)
        if c["name"] == "shorts":
            top, hem = c["top"], c["hem"]
    return P, top, hem, kg


def ways(f, sex):
    """how far every point of the middle body moves to be in each picture, in metres. The edges of the shorts are straight lines and
    not tied to the skin, so near them the way is corrected until edge meets edge"""
    P, top, hem, _ = surface(f, sex, B.MID[1], B.MID[0])
    legs = f.arm < .3
    near = lambda d: np.exp(-(d / .045) ** 4) * legs
    out, kg = [], []
    for v, b in NODES:
        Q, t, h, w = surface(f, sex, v, b)
        Q[:, 0] = np.where(P[:, 0] > 0, np.maximum(Q[:, 0], 0), np.minimum(Q[:, 0], 0))      # thighs that touch end at the middle
        d = Q - P
        d[:, 2] += (t - top) * near(top) + (hem - h) * near(hem)
        out.append(d); kg.append(w)
    return P, out, kg


def cells(P, N, sex, view):
    """the points of the surface that this side shows, and the cell each of them falls into"""
    s = H / R.HEIGHT[sex]
    side = 1 if view == "front" else -1
    x, y = W / 2 + side * P[:, 0] * s, H / 2 - (P[:, 2] - (R.HEIGHT[sex] / 2 - .02)) * s
    i, j, depth = np.floor(x / K).astype(int), np.floor(y / K).astype(int), side * P[:, 1]
    ok = (i >= 0) & (j >= 0) & (i < W // K) & (j < H // K) & (-side * N[:, 1] > -.1)
    c = j * (W // K) + i
    near = np.full(H // K * (W // K), 9.)
    np.minimum.at(near, c[ok], depth[ok])
    k = np.flatnonzero(ok)
    return k[depth[k] < near[c[k]] + .02], c, s, side


def spread(d, on):
    """the way at each cell, softened inside and carried on outside, first from close by, then from further away"""
    out, have = np.zeros_like(d), np.zeros(on.shape)
    on = on.astype(float)
    for s in (.7, 1.6, 3, 6, 14, 40, 120):
        g = nd.gaussian_filter(on, s)
        f = np.stack([nd.gaussian_filter(d[..., i] * on, s) for i in range(2)], 2) / np.maximum(g, 1e-30)[..., None]
        k = np.clip(g / .25, 0, 1) * (1 - have)
        out += f * k[..., None]
        have += k
    return out / np.maximum(have, 1e-9)[..., None]


def outline(a):
    """signed distance to the outline of a picture, in pixels, positive inside; and its slope"""
    on = a > 127
    d = nd.gaussian_filter(nd.distance_transform_edt(on) - nd.distance_transform_edt(~on), .7)
    return d, np.gradient(d, axis=1), np.gradient(d, axis=0)


def snap(m, mid, pic, rows):
    """the outline of a round body is made of other points of skin than that of a flat one: moves the ways near the outline until
    it falls on the outline of the picture"""
    y, x = np.mgrid[rows, :W // K] * K + (K - 1) / 2
    at = lambda a, dx=0, dy=0: nd.map_coordinates(a, [y + dy, x + dx], order=1, mode="nearest")
    here = at(mid[0])
    for _ in range(12):
        d, gx, gy = (at(a, m[..., 0], m[..., 1]) for a in pic)
        off = d - here
        w = np.exp(-(here / 5) ** 2) * (np.abs(off) < 11)
        n = np.maximum(gx ** 2 + gy ** 2, .3)
        s = nd.gaussian_filter(w, 1.1) + .03
        m = m - np.stack([nd.gaussian_filter(w * off * g / n, 1.1) / s for g in (gx, gy)], 2)
    return m


def seen(a, f):
    """cells of the middle body where this picture is not empty"""
    a = a.reshape(H // K, K, W // K, K).max((1, 3)) > 0
    y, x = np.mgrid[:H // K, :W // K]
    x, y = ((np.round(c + f[..., i] / K)).astype(int).clip(0, n - 1) for c, i, n in ((x, 0, W // K), (y, 1, H // K)))
    return nd.binary_dilation(a[y, x], np.ones((3, 3)), iterations=2)


def person(sex):
    f = fields()
    P, D, kg = ways(f, sex)
    N = R.normals(P, f.F)
    line = H / 2 - (R.HEM[sex] - (R.HEIGHT[sex] / 2 - .02)) * H / R.HEIGHT[sex]          # the hem; on heavy legs it lies up to 3 px higher
    hem = int((line - K / 2) // K) + 1                                                   # first row of cells below it

    def outlines(a):
        """of the cloth as if it went on below the hem, and of the skin as if it went on above: near the hem only the sides count"""
        cloth, skin = a.copy(), a.copy()
        cloth[int(line) - 4:], skin[:int(line) + 2] = a[int(line) - 5], a[int(line) + 2]
        return outline(cloth), outline(skin)

    for view in ("front", "back"):
        k, c, s, side = cells(P, N, sex, view)
        parts = [(slice(0, hem), k[P[k, 2] >= R.HEM[sex]]), (slice(hem, H // K), k[P[k, 2] < R.HEM[sex]])]        # cloth and skin move on their own
        mid = outlines(np.asarray(Image.open(f"{SRC}/{sex}-{view}-mask2.png").resize((W, H), Image.LANCZOS))[..., 3])
        im, far = np.zeros((H // K * B.LEVELS, W // K * 4, 3), np.uint8), 0
        for j, d in enumerate(D):
            i, b = divmod(j, 4)
            a = np.asarray(Image.open(f"{DST}/{sex}-{view}-{b}{i}.webp"))[..., 3]
            m = np.zeros((H // K, W // K, 2))
            for (rows, q), here, there in zip(parts, mid, outlines(a)):
                n = np.bincount(c[q], minlength=H // K * (W // K)).astype(float)
                t = np.stack([np.bincount(c[q], v[q], len(n)) / np.maximum(n, 1) for v in (side * d[:, 0] * s, -d[:, 2] * s)], 1).reshape(m.shape)
                m[rows] = snap(spread(t[rows], n.reshape(m.shape[:2])[rows] > 0), here, there, rows)
            t = im[i * H // K:(i + 1) * H // K, b * W // K:(b + 1) * W // K]
            t[..., :2] = (128 + STEP * m).round().clip(0, 255)
            t[..., 2] = 255 * seen(a, m)
            far = max(far, np.abs(m[t[..., 2] > 0]).max())
        Image.fromarray(im).save(f"{DST}/{sex}-{view}-shift.webp", lossless=True, method=6)
        print(sex, view, "furthest", round(far, 1), "of", round(127 / STEP, 1), "px", flush=True)
    return f"{sex}:[" + ",".join("[" + ",".join(f"{kg[i * 4 + b]:.2f}" for i in range(B.LEVELS)) + "]" for b in range(4)) + "]"


if __name__ == "__main__":
    sys.path[:] = PATH      # bpy puts its own scripts first, where the two workers would take them for bpy itself and never start
    with get_context("spawn").Pool(2) as p:
        print("const FIG_KG = {" + ", ".join(p.map(person, "mf")) + "};")
