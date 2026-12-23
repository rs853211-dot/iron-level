"""build.py RENDERDIR: pictures of render.py -> body/<sex>-<view>-<build><level>.webp and body/<sex>-<view>-map.webp
The map belongs to the body in the middle (body.MID). It is one picture whose alpha holds 20 tiles, used by figBend() in index.html:
row 1, 2: per group the muscles, then their outline (TW × TH each); row 3: seven soft weights that add up to 1 and say
which group's level a pixel is taken from (the last one: head, hands, feet), then the clothes, a third of the size."""
import os, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.spatial import ConvexHull

SRC = sys.argv[1]
DST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../body")
os.makedirs(DST, exist_ok=True)
TW, TH = 300, 750
SHORTS = {"m": (.785, .955), "f": (.70, .87)}
H = {"m": 1.86, "f": 1.70}


def picture(name):
    """render <sex>-<view>-<build>-<level>.png -> webp"""
    if not os.path.exists(f"{SRC}/{name}.png"):
        return print(name, "not rendered yet")
    a = np.asarray(Image.open(f"{SRC}/{name}.png")).astype(float)
    a[..., 3][a[..., 3] < 6] = 0
    Image.fromarray(a.round().astype(np.uint8)).save(f"{DST}/{name[:-2]}{name[-1]}.webp", quality=82, alpha_quality=80, method=6)


def pack(sex, view):
    k = f"{sex}-{view}"
    if not os.path.exists(f"{SRC}/{k}-mask2.png"):
        return print(k, "mask not rendered yet")
    m = [np.asarray(Image.open(f"{SRC}/{k}-mask{p}.png")).astype(float) / 255 for p in range(3)]
    body = m[0][..., 3]
    g = [m[p][..., c] for p in range(2) for c in range(3)]
    rest, cloth = m[2][..., 0], m[2][..., 1]
    h, w = body.shape
    # nearest group for every pixel, then softened
    seeds = np.stack([x > .5 for x in g] + [rest > .5])
    lo, hi = (round(h - (z + .02) / H[sex] * h) for z in SHORTS[sex][::-1])
    seeds[2, lo:hi] |= (body[lo:hi] > .5) & ~seeds.any(0)[lo:hi] & (np.abs(np.arange(w) - w / 2) < .20 / H[sex] * h)
    lab = np.where(seeds.any(0), seeds.argmax(0), -1)
    idx = nd.distance_transform_edt(lab < 0, return_distances=False, return_indices=True)
    lab = lab[tuple(idx)]
    W = np.stack([nd.gaussian_filter((lab == i).astype(float), 11) for i in range(7)])
    W /= W.sum(0)
    sheet = np.zeros((TH * 2 + TH // 3, TW * 6))
    fit = lambda x, tw, th: np.asarray(Image.fromarray(x.astype(np.float32)).resize((tw, th), Image.LANCZOS)).clip(0, 1)
    for i in range(6):
        # outline of the whole group: small gaps closed, 2 px line
        c = nd.binary_closing(np.pad(g[i] > .5, 30), nd.generate_binary_structure(2, 1), 16)
        c = nd.binary_fill_holes(nd.gaussian_filter(c.astype(float), 5)[30:-30, 30:-30] > .5)
        if (sex, i) == ("f", 0) and c.any():          # over her top one calm area instead of two muscles
            pts = np.argwhere(c)
            im = Image.new("L", (w, h))
            ImageDraw.Draw(im).polygon([(x, y) for y, x in pts[ConvexHull(pts).vertices].tolist()], fill=255)
            c = nd.gaussian_filter(np.asarray(im) / 255., 6) > .5
            g[i] = nd.gaussian_filter(c.astype(float), 1.2) * body
        sheet[:TH, i * TW:(i + 1) * TW] = fit(g[i], TW, TH)
        d = nd.distance_transform_edt(c) - nd.distance_transform_edt(~c)
        ring = np.clip(2.3 - np.abs(d - 1.0), 0, 1) if c.any() else d * 0
        sheet[TH:2 * TH, i * TW:(i + 1) * TW] = fit(ring * (nd.binary_dilation(body > .5, iterations=2)), TW, TH)
    for i in range(7):
        sheet[2 * TH:, i * (TW // 3):(i + 1) * (TW // 3)] = fit(W[i], TW // 3, TH // 3)
    sheet[2 * TH:, 7 * (TW // 3):8 * (TW // 3)] = fit(cloth, TW // 3, TH // 3)
    A = (sheet * 255).round()
    A[A < 4] = 0
    A[:2 * TH] = np.where(A[:2 * TH] > 250, 255, A[:2 * TH])
    out = np.full((*A.shape, 4), 255, np.uint8)
    out[..., 3] = A
    Image.fromarray(out).save(f"{DST}/{k}-map.webp", lossless=True, exact=True, method=6)


if __name__ == "__main__":
    with Pool() as p:
        p.map(picture, [f"{s}-{v}-{b}-{i}" for s in "mf" for v in ("front", "back") for b in range(4) for i in range(4)])
        p.starmap(pack, [(s, v) for s in "mf" for v in ("front", "back")])
    size = {f: os.path.getsize(f"{DST}/{f}") for f in sorted(os.listdir(DST))}
    print({k: sum(n for f, n in size.items() if f.endswith(k + ".webp")) // 1024 for k in ("map", "shift", "")}, "KB")
