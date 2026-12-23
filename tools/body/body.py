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


# builds, light to heavy: the body mass index each is shaped for at the height of the model. None: the body as MakeHuman gives it.
BUILDS = {"m": (18.2, None, 29.5, 38.0), "f": (None, 23.5, 29.5, 37.0)}
BASE = {"m": 1, "f": 0}


def raw(sex, v, dw=0.0, face=0.0):
    """v 0..1: from someone who has just started to a strong athlete; dw moves the weight slider, face 0..1 fills cheeks and chin"""
    lerp = lambda a, b: a + (b - a) * v
    if sex == "m":
        mu, we, h = lerp(.30, 1.0), lerp(.47, .52), .05
        ex = [("armslegs/#-upperarm-muscle-incr", lerp(-.1, 1.0)), ("armslegs/#-lowerarm-muscle-incr", lerp(0, .8)),
              ("armslegs/#-upperarm-shoulder-muscle-incr", lerp(0, .9)), ("armslegs/#-upperleg-muscle-incr", lerp(0, .7)),
              ("armslegs/#-lowerleg-muscle-incr", lerp(.1, .8)), ("torso/torso-muscle-pectoral-incr", lerp(0, .9)),
              ("torso/torso-muscle-dorsi-incr", lerp(0, 1.0)), ("stomach/stomach-tone-incr", lerp(.3, 1.0)), ("torso/torso-vshape-incr", lerp(-.25, .35)),
              ("neck/neck-scale-horiz-incr", lerp(0, .25))]
    else:
        mu, we, h = lerp(.32, .86), lerp(.45, .46), 0
        ex = [("armslegs/#-upperarm-muscle-incr", lerp(-.1, .7)), ("armslegs/#-lowerarm-muscle-incr", lerp(0, .5)),
              ("armslegs/#-upperarm-shoulder-muscle-incr", lerp(0, .7)), ("armslegs/#-upperleg-muscle-incr", lerp(0, .7)),
              ("armslegs/#-lowerleg-muscle-incr", lerp(0, .7)), ("torso/torso-muscle-dorsi-incr", lerp(0, .7)),
              ("stomach/stomach-tone-incr", lerp(.3, 1.0)), ("buttocks/buttocks-volume-incr", lerp(0, .3))]
    if face:
        ex += [("head/head-fat-incr", .75 * face), ("neck/neck-double-incr", .55 * face)]
    pos = [(n, k) for n, k in ex if k > 0] + [(n.replace("incr", "decr"), -k) for n, k in ex if k < 0]
    return M.morph(sex, mu, we + dw, pos, h)


_ref, _fat, _slim, _done = {}, {}, {}, {}


def reference(sex):
    if sex not in _ref:
        _ref[sex] = raw(sex, .5)
    return _ref[sex]


def fat(sex):
    """where fat sits: thickness per vertex, 1 = the belly of a man, the hips of a woman"""
    if sex in _fat:
        return _fat[sex]
    r = M.pose(reference(sex), POSE[sex])
    r[:, 1] -= r[:13380, 1].min()
    P, N = M.blender(r), M.blender(M.normals(r))
    x, z = np.abs(P[:, 0]), P[:, 2] / (P[:13380, 2].max())        # height as a share of the body
    front, back, side = np.clip(-N[:, 1], 0, 1), np.clip(N[:, 1], 0, 1), np.abs(N[:, 0])
    G = lambda c, w: np.exp(-((z - c) / w) ** 2)
    _, names, W = M.rig()
    sel = lambda *pre: np.clip(W[:, [i for i, b in enumerate(names) if b.startswith(pre)]].sum(1), 0, 1)
    up, low, end = sel("upperarm", "shoulder01"), sel("lowerarm"), sel("wrist", "finger", "metacarpal", "foot", "toe")
    head = sel("head", "jaw", "neck03", "oculi", "orbicul", "oris", "levator", "risor", "special", "tempor", "tongue", "eye")
    neck, thigh, calf = sel("neck01", "neck02"), sel("upperleg"), sel("lowerleg")
    trunk = np.clip(1 - up - low - end - head - neck - thigh - calf, 0, 1)
    if sex == "m":
        T = .10 + 1.45 * front * G(.600, .080) + 1.05 * side * G(.605, .080) + .42 * back * G(.62, .09) + .40 * front * G(.735, .045) + .24 * back * G(.77, .09) + .40 * back * G(.515, .05)
        L = .15 + .20 * np.clip((z - .30) / .18, 0, 1)
        t = trunk * T + up * .19 + low * .09 + neck * .24 + thigh * L + calf * .14
    else:
        T = .13 + 1.0 * front * G(.595, .080) + .80 * side * G(.545, .055) + .62 * side * G(.625, .065) + .42 * back * G(.62, .09) + .36 * front * G(.725, .045) + .28 * back * G(.77, .09) + .80 * back * G(.515, .06)
        L = .22 + .46 * np.clip((z - .30) / .18, 0, 1)
        t = trunk * T + up * .27 + low * .10 + neck * .18 + thigh * L + calf * .18
    t2 = trunk * .75 + up * .55 + low * .30 + neck * .30 + thigh * .80 + calf * .50      # what a light body has less of
    _fat[sex], _slim[sex] = (M.smooth(np.stack([a] * 3, 1), 14)[:, 0] * (1 - end) for a in (t, t2))
    return _fat[sex]


FULL = {"m": .085, "f": .080}     # metres of fat at the thickest place where s = 1


def shaped(sex, v, s):
    """s: 0 as MakeHuman gives it, above it heavier: a little of the slider, more and more an own layer of fat"""
    p = raw(sex, v, .32 * min(s, 1), min(s, 1.2) / 1.2)
    n = M.smooth(M.normals(p), 6)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    return p + n * (fat(sex) * FULL[sex] * 10 * s ** 1.25)[:, None]


def slimmed(sex, v, a):
    """the slider down, then flesh taken off all over, a: metres where it is most"""
    fat(sex)
    p = raw(sex, v, -.44)
    n = M.smooth(M.normals(p), 6)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    return p - n * (_slim[sex] * 10 * a)[:, None]


def bmi(p):
    h = np.ptp(p[:13380, 1]) / 10
    return M.volume(p) * M.DENSITY / h ** 2


def build(sex, v, b):
    """the unposed body of build b on the shared skeleton, and how far it is from the plain one"""
    k = (sex, round(v, 3), b)
    if k not in _done:
        want, ref = BUILDS[sex][b], reference(sex)
        f = lambda s: M.lock(shaped(sex, v, s), ref)
        if want is None:
            s = 0.
        elif want < 21:
            want += 2.4 * v                           # muscles keep some of their weight
            lo, hi = 0., .016
            for _ in range(12):
                s = (lo + hi) / 2
                lo, hi = (s, hi) if bmi(M.lock(slimmed(sex, v, s), ref)) > want else (lo, s)
            _done[k] = M.lock(slimmed(sex, v, s), ref), -s
            return _done[k]
        else:
            lo, hi = 0., 2.6
            for _ in range(14):
                s = (lo + hi) / 2
                lo, hi = (s, hi) if bmi(f(s)) < want else (lo, s)
        _done[k] = f(s), s
    return _done[k]


def pose_of(sex, b):
    """heavier people carry the arms further out and stand a little wider"""
    d = max(0, b - BASE[sex]) / 2 if sex == "m" else b / 3
    q = dict(POSE[sex])
    q["upperarm01"] = [(Z, q["upperarm01"][0][1] + 6 * d), q["upperarm01"][1]]
    q["upperleg01"] = [(Z, q["upperleg01"][0][1] + 3 * d)]
    return q


def person(sex, v, b=None):
    b = BASE[sex] if b is None else b
    q = pose_of(sex, b)
    p = M.pose(build(sex, v, b)[0], q)
    p[:, 1] -= M.pose(reference(sex), q)[:13380, 1].min()
    return p
