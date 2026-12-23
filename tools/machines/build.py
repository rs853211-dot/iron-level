"""python build.py RENDERDIR [render log …] — cuts the renders to webp in gear/ and rewrites the GM_ART table in index.html"""
import json, os, re, sys
import numpy as np
from PIL import Image

root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
src, logs = sys.argv[1], sys.argv[2:]
U = 27                                   # map units per metre
SCALE = {"rack": 22.5, "cable": 28, "chin": 23.5}      # drawn a little off true size so neighbours keep their gap on the owner's layout
os.makedirs(f"{root}/gear/top", exist_ok=True)
os.makedirs(f"{root}/gear/side", exist_ok=True)


def feather(im, px, shade=1.0):
    """the soft floor shadow fades out before the edge of the picture"""
    a = np.asarray(im).astype(np.float32).copy()
    h, w = a.shape[:2]
    y, x = np.mgrid[0:h, 0:w]
    d = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)) / px
    k = np.clip(d, 0, 1)
    k = k * k * (3 - 2 * k)
    al = a[..., 3] / 255
    solid = np.clip((al - 0.75) / 0.2, 0, 1)
    a[..., 3] = 255 * al * (solid + (1 - solid) * k * shade)
    return Image.fromarray(a.round().astype(np.uint8), "RGBA")


tops = {}
for l in logs:
    for ln in open(l):
        if ln.startswith("@@"):
            r = json.loads(ln[2:])
            if "top" in r:
                tops[r["name"]] = r["top"]
for f in sorted(os.listdir(src)):
    m = re.fullmatch(r"([\w-]+)-(top|side)\.png", f)
    if not m:
        continue
    n, kind = m.groups()
    im = Image.open(f"{src}/{f}").convert("RGBA")
    if kind == "side":
        im = feather(im, im.width * 0.09, 0.6)
    elif n in tops:
        im = feather(im, tops[n][2] / (tops[n][0] + tops[n][2]) * im.width / 2)
    im.save(f"{root}/gear/{kind}/{n}.webp", quality=76, alpha_quality=60, method=6)
if tops:
    p = f"{root}/index.html"
    s = open(p, encoding="utf8").read()
    old = re.search(r"const GM_ART = (\{.*?\});", s)
    t = json.loads(old.group(1)) if old and old.group(1) != "{}" else {}
    for n, (hx, hy, mg) in tops.items():
        u = SCALE.get(n, U)
        t[n] = [round(hx * u, 1), round(hy * u, 1), round(mg * u, 1)]
    if old:
        s = s[:old.start(1)] + json.dumps(dict(sorted(t.items())), separators=(",", ":")) + s[old.end(1):]
        open(p, "w", encoding="utf8").write(s)
print(len(tops), "tops;", sum(os.path.getsize(os.path.join(d, x)) for d, _, fs in os.walk(f"{root}/gear") for x in fs) // 1024, "KB")
