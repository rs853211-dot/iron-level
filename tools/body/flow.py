"""flow.py: how the body moves in the picture from one build to the next -> body/<sex>-<view>-flow.webp,
and the table FIG_KG of index.html (printed): kilograms per cubic metre of body height, per build and strength level.
One tile per step (build 0 to 1, 1 to 2, 2 to 3), the upper row untrained, the lower one strong, a quarter of the picture's size: red and green are the way to the right and
down in quarter pixels of the 400 × 1000 picture, 128 is none. It belongs to the point half way between the two builds."""
import os
import numpy as np
from PIL import Image
from scipy import ndimage as nd
import body as B
import mesh as M

DST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../body")
W, H, K = 400, 1000, 4
HEIGHT = {"m": 1.86, "f": 1.70}     # as in render.py
BODY = 13380


def project(P, sex, view):
    s = H / HEIGHT[sex]
    x = P[:, 0] if view == "front" else -P[:, 0]
    return np.stack([W / 2 + x * s, H / 2 - (P[:, 2] - (HEIGHT[sex] / 2 - .02)) * s], 1)


def field(sex, view, b, v):
    p, q = (M.blender(B.person(sex, v, k)) for k in (b, b + 1))
    n = M.normals(B.person(sex, v, b))
    face = (n[:, 2] if view == "front" else -n[:, 2])[:BODY] > -.15        # MakeHuman looks along +z
    a, c = project(p, sex, view)[:BODY][face], project(q, sex, view)[:BODY][face]
    mid, d = (a + c) / 2, c - a
    w, h = W // K, H // K
    ix, iy = (np.clip((mid[:, i] / K - .5).round().astype(int), 0, m - 1) for i, m in ((0, w), (1, h)))
    near = (p[:BODY, 1] if view == "front" else -p[:BODY, 1])[face]         # the arm before the hip counts, not what is behind it
    ww = np.exp(-near / .04)
    num = np.zeros((h, w, 2)); den = np.zeros((h, w))
    np.add.at(num, (iy, ix), d * ww[:, None]); np.add.at(den, (iy, ix), ww)
    num /= np.maximum(den, 1e-30)[..., None]; den = (den > 0).astype(float)    # one say per cell: hands have far more points than arms
    out, have = np.zeros((h, w, 2)), np.zeros((h, w))
    for s in (1.2, 2.5, 5, 10, 25, 60):                                     # close by where there is skin, from further away outside
        g = nd.gaussian_filter(den, s)
        f = np.stack([nd.gaussian_filter(num[..., i], s) for i in range(2)], 2) / np.maximum(g, 1e-30)[..., None]
        k = np.clip(g / .02, 0, 1) * (1 - have)
        out += f * k[..., None]; have += k
    out /= np.maximum(have, 1e-9)[..., None]
    return np.stack([nd.gaussian_filter(out[..., i], 1.0) for i in range(2)], 2)


if __name__ == "__main__":
    for sex in "mf":
        for view in ("front", "back"):
            f = np.concatenate([np.concatenate([field(sex, view, b, v) for b in range(3)], 1) for v in (0, 1)])
            print(sex, view, "largest step", np.abs(f).max().round(1), "px")
            im = np.full((*f.shape[:2], 3), 128, np.uint8)
            im[..., :2] = (128 + 4 * f).round().clip(0, 255)
            Image.fromarray(im).save(f"{DST}/{sex}-{view}-flow.webp", lossless=True, method=6)
    print("const FIG_KG = {" + ", ".join(f'{s}:[' + ",".join("[" + ",".join(
        f"{M.volume(p) * M.DENSITY / (np.ptp(p[:BODY, 1]) / 10) ** 3:.2f}" for p in (B.build(s, v, b)[0] for v in (0, 1 / 3, 2 / 3, 1))) + "]" for b in range(4)) + "]" for s in "mf") + "};")
