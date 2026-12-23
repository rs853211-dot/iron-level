"""One person at one strength level: morphs + pose, as numpy arrays on the MakeHuman topology."""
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


def raw(sex, v):
    """v 0..1: from someone who has just started to a strong athlete"""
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
    pos = [(n, k) for n, k in ex if k > 0] + [(n.replace("incr", "decr"), -k) for n, k in ex if k < 0]
    return M.morph(sex, mu, we, pos, h)


_ref = {}


def person(sex, v):
    ref = _ref.setdefault(sex, raw(sex, .5))
    p = M.pose(M.lock(raw(sex, v), ref), POSE[sex])
    r = M.pose(ref, POSE[sex])
    p[:, 1] -= r[:13380, 1].min()
    return p
