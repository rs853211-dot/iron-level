"""One person at one strength level and one build: morphs + pose, as numpy arrays on the MakeHuman topology."""
import numpy as np
import mesh as M

Z = (0, 0, 1)
X = (1, 0, 0)
Y = (0, 1, 0)
TW = 14
CURL = {f"finger{i}-{k}": [(Z, -a)] for i, aa in {2: (7, 13, 7), 3: (11, 18, 10), 4: (15, 22, 12), 5: (18, 23, 12)}.items() for k, a in zip((1, 2, 3), aa)}
CURL["finger1-1"] = [(X, 38), (Y, -10), (Z, 34)]
CURL["finger2-1"] = CURL["finger2-1"] + [(X, 7)]
CURL["finger4-1"] = CURL["finger4-1"] + [(X, -5)]
CURL["finger5-1"] = CURL["finger5-1"] + [(X, -11)]
POSE = {
    "m": {"clavicle": [(Z, -3)], "upperarm01": [(Z, -33), (X, 3)], "lowerarm01": [(X, -14)], "lowerarm02": [("twist", TW / 2)],
          "wrist": [("twist", TW / 2)], "upperleg01": [(Z, -5.5)], "foot": [(Z, 5), (Y, 9)], **CURL},
    "f": {"clavicle": [(Z, -2)], "upperarm01": [(Z, -34), (X, 3)], "lowerarm01": [(X, -12)], "lowerarm02": [("twist", TW / 2)],
          "wrist": [("twist", TW / 2)], "upperleg01": [(Z, -5)], "foot": [(Z, 5), (Y, 8)], **CURL},
}


# What a body is made of. Two people of the same weight: one who has never trained and one at the top. Everybody else lies between them.
# bmi: body mass index of the four builds at the height of the model, drawn: what the muscles add that render.py draws on top;
# the rest are MakeHuman's sliders.
AT = "armslegs/#-"
SOFT = {
 "m": dict(bmi=(18.2, 23.5, 29.5, 38.0), muscle=0., height=.05, sliders={
    AT + "upperarm-muscle": -.35, AT + "lowerarm-muscle": -.2, AT + "upperarm-shoulder-muscle": -.4, AT + "upperleg-muscle": -.2, AT + "lowerleg-muscle": -.2,
    "torso/torso-muscle-pectoral": -.3, "torso/torso-muscle-dorsi": -.4, "stomach/stomach-tone": -.3, "torso/torso-vshape": -.5, "neck/neck-scale-horiz": -.15}),
 "f": dict(bmi=(18.2, 23.0, 29.0, 36.5), muscle=0., height=0., sliders={
    AT + "upperarm-muscle": -.3, AT + "lowerarm-muscle": -.2, AT + "upperarm-shoulder-muscle": -.3, AT + "upperleg-muscle": -.2, AT + "lowerleg-muscle": -.2,
    "torso/torso-muscle-dorsi": -.3, "stomach/stomach-tone": -.3, "buttocks/buttocks-volume": -.2}),
}
UP = {AT + "upperarm-muscle": 1, AT + "lowerarm-muscle": .8, AT + "upperarm-shoulder-muscle": 1, "torso/torso-muscle-pectoral": .9,
      "torso/torso-muscle-dorsi": 1, "neck/neck-scale-horiz": .3}
LEG = {AT + "upperleg-muscle": .8, AT + "lowerleg-muscle": .9}
FUP = {AT + "upperarm-muscle": .35, AT + "lowerarm-muscle": .2, AT + "upperarm-shoulder-muscle": .5, "torso/torso-muscle-dorsi": .5}
FLEG = {AT + "upperleg-muscle": .7, AT + "lowerleg-muscle": .6, "buttocks/buttocks-volume": .5}


def times(d, k):
    return {n: x * k for n, x in d.items()}


FIT = {
 "m": dict(bmi=(19.7, 24.4, 29.8, 38.0), drawn=(1.4, 1.4, 1.0, .6), muscle=1., height=.05, builds=(
    dict(weight=.40, sliders={**times(UP, .35), **times(LEG, .7), "torso/torso-muscle-pectoral": .1, "stomach/stomach-tone": 1, "torso/torso-vshape": .6, "measure/measure-shoulder-dist": .35}),
    dict(weight=.50, sliders={**UP, **LEG, "torso/torso-muscle-pectoral": .6, "stomach/stomach-tone": 1, "torso/torso-vshape": .8, "measure/measure-shoulder-dist": .6}),
    dict(weight=.74, sliders={**times(UP, 1.15), **times(LEG, 1.05), "stomach/stomach-tone": 1, "torso/torso-vshape": .7, "measure/measure-shoulder-dist": .8}),
    dict(weight=.74, sliders={**times(UP, 1.3), **times(LEG, .8), "stomach/stomach-tone": .4, "torso/torso-vshape": .1, "measure/measure-shoulder-dist": 1.}))),
 "f": dict(bmi=(19.4, 23.0, 28.2, 35.2), drawn=(.7, .6, .5, .3), muscle=.78, height=0., builds=(
    dict(weight=.45, sliders={**times(FUP, .8), **times(FLEG, .9), "stomach/stomach-tone": 1}),
    dict(weight=.52, sliders={**FUP, **FLEG, "stomach/stomach-tone": 1}),
    dict(weight=.80, sliders={**FUP, **FLEG, "stomach/stomach-tone": 1}),
    dict(weight=1.05, sliders={**times(FUP, .5), **times(FLEG, .8), "stomach/stomach-tone": .5}))),
}
LEVELS = 4         # pictures per build, evenly spaced between the two
MID = (1, .5)      # build and level of the one body all pictures are bent from (flow.py)


def raw(sex, muscle, weight, sliders, height):
    return M.morph(sex, muscle, weight, [(n + ("-incr" if x > 0 else "-decr"), abs(x)) for n, x in sliders.items() if x], height)


_ref, _done, _where, _mix = {}, {}, {}, {}


def reference(sex):
    """the body the muscles are drawn on; its skeleton is everybody's skeleton"""
    if sex not in _ref:
        up = {AT + "upperarm-muscle": .45, AT + "lowerarm-muscle": .4, AT + "upperarm-shoulder-muscle": .45, AT + "upperleg-muscle": .35, AT + "lowerleg-muscle": .45,
              "torso/torso-muscle-pectoral": .45, "torso/torso-muscle-dorsi": .5, "stomach/stomach-tone": .65, "torso/torso-vshape": .05, "neck/neck-scale-horiz": .125}
        fe = {AT + "upperarm-muscle": .3, AT + "lowerarm-muscle": .25, AT + "upperarm-shoulder-muscle": .35, AT + "upperleg-muscle": .35, AT + "lowerleg-muscle": .35,
              "torso/torso-muscle-dorsi": .35, "stomach/stomach-tone": .65, "buttocks/buttocks-volume": .15}
        _ref[sex] = raw("m", .65, .495, up, .05) if sex == "m" else raw("f", .59, .455, fe, 0)
    return _ref[sex]


def drawn(sex):
    """the reference, posed: muscles.py and the outlines in render.py are drawn on it"""
    p = M.pose(reference(sex), POSE[sex])
    p[:, 1] -= p[:13380, 1].min()
    return p


def where(sex):
    """per vertex: where a trained body has flesh to lose, and where fat settles on a heavy one"""
    if sex in _where:
        return _where[sex]
    r = drawn(sex)
    P, N = M.blender(r), M.blender(M.normals(r))
    z = P[:, 2] / P[:13380, 2].max()
    front, back, side = np.clip(-N[:, 1], 0, 1), np.clip(N[:, 1], 0, 1), np.abs(N[:, 0])
    G = lambda c, w: np.exp(-((z - c) / w) ** 2)
    _, names, W = M.rig()
    sel = lambda *pre: np.clip(W[:, [i for i, b in enumerate(names) if b.startswith(pre)]].sum(1), 0, 1)
    up, low, end = sel("upperarm", "shoulder01"), sel("lowerarm"), sel("wrist", "finger", "metacarpal", "foot", "toe")
    head = sel("head", "jaw", "neck03", "oculi", "orbicul", "oris", "levator", "risor", "special", "tempor", "tongue", "eye")
    neck, thigh, calf = sel("neck01", "neck02"), sel("upperleg"), sel("lowerleg")
    trunk = np.clip(1 - up - low - end - head - neck - thigh - calf, 0, 1)
    k = np.clip((z - .62) / .12, 0, 1)                                      # 0 waist, 1 chest
    lose = trunk * (.95 - .55 * k) + up * .42 + low * .25 + neck * .35 + thigh * .9 + calf * .5
    if sex == "m":
        T = .10 + 1.45 * front * G(.600, .080) + 1.05 * side * G(.605, .080) + .42 * back * G(.62, .09) + .40 * front * G(.735, .045) + .24 * back * G(.77, .09) + .40 * back * G(.515, .05)
        L = .15 + .20 * np.clip((z - .30) / .18, 0, 1)
        gain = trunk * T + up * .19 + low * .09 + neck * .24 + thigh * L + calf * .14
    else:
        T = .13 + 1.0 * front * G(.595, .080) + .80 * side * G(.545, .055) + .62 * side * G(.625, .065) + .42 * back * G(.62, .09) + .36 * front * G(.725, .045) + .28 * back * G(.77, .09) + .80 * back * G(.515, .06)
        L = .22 + .46 * np.clip((z - .30) / .18, 0, 1)
        gain = trunk * T + up * .27 + low * .10 + neck * .18 + thigh * L + calf * .18
    _where[sex] = [M.smooth(np.stack([a] * 3, 1), 14)[:, 0] * (1 - end) for a in (lose, gain)]
    return _where[sex]


def bmi(p):
    h = np.ptp(p[:13380, 1]) / 10
    return M.volume(p) * M.DENSITY / h ** 2


def bisect(f, want, lo, hi, n=12):
    for _ in range(n):
        s = (lo + hi) / 2
        lo, hi = (s, hi) if bmi(f(s)) < want else (lo, s)
    return f(s), s


def end(sex, fit, b):
    """one of the eight corner bodies, unposed, on the shared skeleton; and what brought it to its weight"""
    k = (sex, fit, b)
    if k in _done:
        return _done[k]
    ref, c = reference(sex), (FIT if fit else SOFT)[sex]
    want = c["bmi"][b]
    if not fit:                                # the weight slider alone
        full = max(0, (want - 27) / 11)
        face = {"head/head-fat": .75 * full, "neck/neck-double": .55 * full}
        p, s = bisect(lambda s: M.lock(raw(sex, c["muscle"], s, {**c["sliders"], **face}, c["height"]), ref), want, -.3, 1.6)
        if b > 1:                              # MakeHuman folds the flanks of heavy people like paper
            z = drawn(sex)[:, 1] / np.ptp(drawn(sex)[:13380, 1])
            q = M.blender(drawn(sex))
            navel = np.exp(-(q[:, 0] / .06) ** 4) * (q[:, 1] < 0)
            p = M.smooth(p, 5 * b, np.exp(-((z - .635) / .07) ** 4) * (1 - navel))
        _done[k] = p, s
        return _done[k]
    d = c["builds"][b]
    full = max(0, (want - 27) / 11) * .6
    want -= c["drawn"][b]
    p = M.lock(raw(sex, c["muscle"], d["weight"], {**d["sliders"], "head/head-fat": .75 * full - .25 * (b < 2), "neck/neck-double": .4 * full}, c["height"]), ref)
    n = M.smooth(M.normals(p), 6)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    lose, gain = where(sex)
    _done[k] = bisect(lambda s: p + n * ((gain if s > 0 else lose) * s * 10)[:, None], want, -.03, .10)
    return _done[k]


def build(sex, v, b):
    k = (sex, round(v, 3), b)
    if k not in _mix:
        _mix[k] = end(sex, 0, b)[0] * (1 - v) + end(sex, 1, b)[0] * v
    return _mix[k]


# how they stand: rounded shoulders and a head pushed forward, or chest out and shoulders back
STAND = {"clavicle": (((Z, -4), (Y, -13)), ((Z, 1.5), (Y, 5))), "spine02": (((X, 5),), ((X, -2),)), "spine01": (((X, 7),), ((X, -2),)),
         "neck01": (((X, 7),), ((X, 0),)), "neck02": (((X, 5),), ((X, 1),)), "head": (((X, -19),), ((X, 3),)),
         "spine05": (((X, -4),), ((X, 0),))}


def pose_of(sex, b, v):
    """heavier people carry the arms further out and stand a little wider"""
    d = b / 3
    q = dict(POSE[sex])
    lat = (3, 4, 4, 0)[b] * v * (1 if sex == "m" else .5)                      # broad lats push them out
    arm = q["upperarm01"][0][1] + q["clavicle"][0][1] + 7 * d ** 1.5 * (1 - .4 * v) + lat
    q["upperleg01"] = [(Z, q["upperleg01"][0][1] + 3 * d)]
    slump = (1, 1, .8, .55)[b]
    for k, (a, c) in STAND.items():
        q[k] = [(ax, x * slump + (y - x * slump) * v) for (ax, x), (_, y) in zip(a, c)]
    # the arms hang down whatever the chest and the shoulders do; a little of it stays
    (_, cz), (_, cy) = q["clavicle"]
    lean = sum(q[k][0][1] for k in ("spine05", "spine02", "spine01"))
    q["upperarm01"] = [(Y, -.8 * cy), (Z, -cz), (X, -.85 * lean), (Z, arm), (X, 3)]
    return q


def person(sex, v, b=None):
    b = MID[0] if b is None else b
    q = pose_of(sex, b, v)
    p = M.pose(build(sex, v, b), q)
    p[:, 1] -= M.pose(reference(sex), q)[:13380, 1].min()
    return p
