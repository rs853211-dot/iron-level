"""Every machine of the gym, built from kit.py. MODELS: name -> builder. Front (the person's side) is −y."""
import bmesh
import bpy
from mathutils.geometry import tessellate_polygon
import kit
from kit import *

MODELS, PORTRAIT, OPTS = {}, {}, {}


def model(name, **o):
    def deco(f):
        MODELS[name] = f
        OPTS[name] = o
        return f
    return deco


def sides(f):
    for s in (-1, 1):
        f(s)


# ================= Life Fitness Insignia: weight stack in a rounded cover, platinum frame =================
def lf(yf=-0.62, yb=0.66, foot_w=0.74, tw=0.60, stack_h=1.48, spine=True):
    f = FRAME()
    if spine:
        beam([(0, yf, 0.07), (0, yb, 0.07)], 0.11, 0.09, f)
    beam([(-foot_w / 2, yf, 0.06), (foot_w / 2, yf, 0.06)], 0.09, 0.08, f)
    sides(lambda s: foot((s * foot_w / 2, yf)))
    tower((0, yb), tw, h=stack_h)


@model("m-chest")
def chest():
    lf()
    f = FRAME()
    seat(0, -0.12, 0.50, 0.46, 0.42, 4)
    back(0, 0.17, 0.92, 0.38, 0.72, 10)
    beam([(0, 0.30, 0.08), (0, 0.30, 1.15), (0, 0.55, 1.30)], 0.09, 0.07, f)

    def arm(s):
        pivot((s * 0.22, 0.42, 1.34), w=0.12)
        beam([(s * 0.22, 0.42, 1.34), (s * 0.56, 0.36, 1.30), (s * 0.60, -0.12, 1.06), (s * 0.60, -0.34, 0.98)], 0.06, 0.07, f, 0.12)
        grip((s * 0.57, -0.33, 0.98), (s * 0.30, -0.36, 0.98))
        tube([(s * 0.60, -0.34, 0.98), (s * 0.60, -0.37, 0.84), (s * 0.60, -0.35, 0.72)], 0.018, RUBBER())
    sides(arm)
    beam([(0, -0.30, 0.10), (0, -0.52, 0.26)], 0.05, 0.05, f)
    tread((0, -0.54, 0.27), (0.34, 0.13, 0.025), rot(x=20))


@model("m-fly")
def fly():
    lf()
    f = FRAME()
    seat(0, -0.12, 0.52, 0.44, 0.40, 3)
    back(0, 0.15, 0.98, 0.32, 0.80, 4)
    beam([(0, 0.30, 0.08), (0, 0.30, 1.66)], 0.09, 0.07, f)
    beam([(0, 0.62, 1.42), (0, 0.24, 1.68)], 0.12, 0.09, f)
    box((0, 0.16, 1.70), (0.46, 0.22, 0.10), DARK(), 0.045)

    def arm(s):
        pivot((s * 0.15, 0.13, 1.67), (0, 0, 1), 0.08, 0.16, FRAME())
        beam([(s * 0.15, 0.13, 1.69), (s * 0.62, 0.10, 1.69), (s * 0.90, -0.12, 1.67), (s * 0.92, -0.22, 1.40)], 0.07, 0.07, f, 0.16)
        beam([(s * 0.92, -0.22, 1.42), (s * 0.92, -0.24, 0.92)], 0.05, 0.05, f)
        grip((s * 0.92, -0.32, 1.30), (s * 0.92, -0.32, 0.96), 0.021)
        for z in (1.33, 0.94):
            cyl((s * 0.92, -0.22, z), (s * 0.92, -0.33, z), 0.014, CHROME())
    sides(arm)


@model("m-shp")
def shoulder():
    lf()
    f = FRAME()
    seat(0, -0.10, 0.52, 0.46, 0.42, 6)
    back(0, 0.17, 0.98, 0.36, 0.82, 6)
    beam([(0, 0.30, 0.08), (0, 0.30, 1.25)], 0.09, 0.07, f)

    def arm(s):
        pivot((s * 0.40, 0.44, 0.62), w=0.10)
        beam([(s * 0.12, 0.50, 0.62), (s * 0.46, 0.44, 0.62)], 0.07, 0.07, f, 0)
        beam([(s * 0.48, 0.46, 0.62), (s * 0.56, 0.20, 1.14), (s * 0.56, 0.02, 1.30)], 0.06, 0.07, f, 0.14)
        grip((s * 0.60, 0.00, 1.31), (s * 0.82, 0.02, 1.33), 0.02)
        grip((s * 0.56, 0.00, 1.31), (s * 0.54, -0.20, 1.33), 0.02)
    sides(arm)
    tread((0, -0.55, 0.20), (0.5, 0.16, 0.025), rot(x=22))


@model("m-row")
def row_m():
    lf(-0.62, 0.74)
    f = FRAME()
    seat(0, -0.28, 0.52, 0.42, 0.38, 0)
    beam([(0, 0.10, 0.08), (0, 0.10, 0.80)], 0.08, 0.07, f)
    pad((0, 0.04, 1.02), (0.30, 0.09, 0.42), rot(z=180) @ rot(x=-6))

    def arm(s):
        pivot((s * 0.20, 0.52, 1.40), w=0.12)
        beam([(s * 0.20, 0.52, 1.40), (s * 0.42, 0.46, 1.36), (s * 0.44, 0.30, 1.02)], 0.06, 0.06, f, 0.1)
        grip((s * 0.42, 0.26, 1.00), (s * 0.20, 0.28, 1.00), 0.02)
        grip((s * 0.44, 0.26, 1.00), (s * 0.46, 0.24, 0.78), 0.02)
        cyl((0, 0.28, 0.30), (s * 0.36, 0.28, 0.30), 0.02, CHROME())
        cyl((s * 0.14, 0.28, 0.30), (s * 0.36, 0.28, 0.30), 0.032, RUBBER())
    sides(arm)


@model("hs-bench")
def hs_bench():
    hs_press()


def hs_frame(w=0.86, yb=0.62, yf=-0.60, top=1.55):
    """two bent rails, a cross foot at each end and the rear mast that carries the arms"""
    f = FRAMEH()
    beam([(-w / 2, yb, 0.05), (w / 2, yb, 0.05)], 0.08, 0.08, f, 0)
    beam([(0, yb, 0.05), (0, yf, 0.05)], 0.08, 0.08, f, 0)
    beam([(-0.28, yf, 0.05), (0.28, yf, 0.05)], 0.08, 0.08, f, 0)
    for s in (-1, 1):
        foot((s * w / 2, yb)); foot((s * 0.28, yf))
        beam([(s * (w / 2 - 0.05), yb, 0.05), (s * 0.30, yb - 0.06, 0.70), (s * 0.24, yb - 0.24, top)], 0.075, 0.075, f, 0.2)
    beam([(-0.27, yb - 0.24, top), (0.27, yb - 0.24, top)], 0.09, 0.09, f, 0)


def hs_press(tilt=10, seat_z=0.50, by=0.18, bz=0.92, hand=(0.44, -0.34, 0.98), horn_at=(0.60, 0.10, 1.20), top=1.62, blen=0.74, n=2, rear=False):
    f = FRAMEH()
    hs_frame(top=top)
    seat(0, -0.14, seat_z, 0.40, 0.40, 6, f)
    back(0, by, bz, 0.34, blen, tilt)
    beam([(0, 0.26, 0.08), (0, by + 0.09, bz)], 0.075, 0.075, f, 0)
    hx, hy, hz = hand

    def arm(s):
        p = V((s * 0.30, 0.38, top))
        pivot(p, w=0.16, mat=STEEL())
        beam([p, (s * 0.54, 0.34, top - 0.06), (s * horn_at[0] * 0.92, horn_at[1], horn_at[2]), (s * (hx + 0.10), hy + 0.06, hz)], 0.065, 0.075, f, 0.16)
        if rear:
            beam([(s * 0.44, 0.36, top - 0.02), (s * 0.44, 0.74, top - 0.16)], 0.065, 0.075, f, 0)
            horn((s * 0.44, 0.74, top - 0.16), (0, 1, 0.1), n)
        else:
            horn((s * (horn_at[0] * 0.92 + 0.02), horn_at[1], horn_at[2]), (s, 0, 0), n)
        beam([(s * (hx + 0.12), hy + 0.06, hz), (s * (hx + 0.10), hy, hz)], 0.05, 0.05, f, 0)
        grip((s * (hx + 0.12), hy, hz), (s * (hx - 0.16), hy - 0.03, hz), 0.02)
    sides(arm)


@model("legpress")
def legpress():
    """45° sled: low seat at the front, two rails up to the back, foot plate and plates on the sled"""
    f = FRAMEH()
    a = 38
    R = rot(x=a)
    for s in (-1, 1):
        beam([(s * 0.36, -0.98, 0.05), (s * 0.36, 1.10, 0.05), (s * 0.36, 1.16, 0.16)], 0.08, 0.08, f, 0.05)
        beam([(s * 0.36, 1.10, 0.05), (s * 0.34, 1.12, 1.36)], 0.075, 0.075, f, 0)
        beam([(s * 0.30, -0.36, 0.24), (s * 0.30, 1.12, 1.38)], 0.05, 0.06, f, 0)
        cyl((s * 0.24, -0.30, 0.34), (s * 0.24, 1.06, 1.40), 0.018, CHROME())
        foot((s * 0.36, -0.95)); foot((s * 0.36, 1.08))
    for y, z in ((-0.95, 0.05), (1.10, 0.05), (1.12, 1.34)):
        beam([(-0.38, y, z), (0.38, y, z)], 0.075, 0.075, f, 0)
    # seat and long reclined back
    pad((0, -0.42, 0.30), (0.46, 0.34, 0.09), rot(x=16))
    pad((0, -0.80, 0.56), (0.44, 0.09, 0.72), rot(z=180) @ rot(x=-46))
    pad((0, -1.05, 0.84), (0.26, 0.08, 0.16), rot(z=180) @ rot(x=-46))
    beam([(0, -0.95, 0.06), (0, -0.98, 0.62)], 0.08, 0.07, f, 0)
    sides(lambda s: grip((s * 0.33, -0.55, 0.34), (s * 0.33, -0.36, 0.44), 0.019))
    # the sled
    c = V((0, 0.34, 0.92))
    tread(c, (0.72, 0.035, 0.56), rot(x=-a + 4))
    box(c + V((0, 0.10, 0.04)), (0.56, 0.14, 0.12), f, 0.02, rot(x=a))

    def side(s):
        beam([(s * 0.20, 0.50, 0.98), (s * 0.44, 0.52, 1.00)], 0.07, 0.07, f, 0)
        horn((s * 0.43, 0.50, 0.99), (s, 0, 0), 3, length=0.30)
    sides(side)


# ---------------- more Life Fitness ----------------
@model("mach")
def mach():
    """any selectorized machine: stack, seat, back and a cable arm"""
    lf()
    f = FRAME()
    seat(0, -0.12, 0.50, 0.46, 0.42, 4)
    back(0, 0.17, 0.92, 0.38, 0.72, 8)
    beam([(0, 0.30, 0.08), (0, 0.30, 1.10)], 0.09, 0.07, f)
    sides(lambda s: grip((s * 0.29, -0.22, 0.52), (s * 0.29, 0.02, 0.52), 0.019))
    sides(lambda s: beam([(s * 0.05, 0.02, 0.36), (s * 0.29, 0.02, 0.36), (s * 0.29, 0.02, 0.50)], 0.04, 0.04, f, 0.05))


@model("m-lat", az=30, el=18)
def lat():
    """Insignia Pulldown after the owner's photo: two independent arms over the head, a bent column with thigh rollers,
    the seat on a linkage in front of it, the weight stack beside the person behind two dark covers"""
    f = FRAME()
    x, tx, ty, h = 0.24, -0.50, 0.12, 1.42
    # stack: covers left and right of the open slot, arched cap
    tower((tx, ty), 0.62, 0.26, h)
    for s in (-1, 1):
        box((tx + s * 0.145, ty - 0.118, h / 2 + 0.02), (0.20, 0.03, h - 0.16), SMOKE(), 0.012)
        box((tx + s * 0.145, ty - 0.136, h - 0.13), (0.17, 0.004, 0.10), DARK(), 0.002)
    beam([(tx - 0.29, ty, h - 0.06), (tx - 0.20, ty, h + 0.025), (tx + 0.20, ty, h + 0.025), (tx + 0.29, ty, h - 0.06)], 0.26, 0.07, f, 0.12, 0.03)
    # front column between the legs, bent back to the head; straight rear column; base tubes
    tube([(x, -0.10, 0.03), (x, -0.07, 0.86), (x, 0.40, 1.36)], 0.058, f, 0.26)
    tube([(x, 0.62, 0.03), (x, 0.62, 1.40)], 0.050, f)
    tube([(x, -0.09, 0.17), (x, 0.62, 0.17)], 0.046, f)
    tube([(x, 0.36, 1.33), (x, 0.62, 1.33)], 0.046, f)
    tube([(tx + 0.26, ty + 0.06, 0.98), (x, 0.62, 0.98)], 0.036, f)
    tube([(tx + 0.26, ty + 0.06, 0.14), (x, 0.62, 0.14)], 0.036, f)
    box((x, -0.10, 0.025), (0.25, 0.15, 0.05), RUBBER(), 0.022)
    box((x, 0.62, 0.025), (0.20, 0.14, 0.05), RUBBER(), 0.022)
    # head with the two pivots
    cyl((x - 0.21, 0.45, 1.33), (x + 0.21, 0.45, 1.33), 0.042, f, 0.006)
    sides(lambda s: cyl((x + s * 0.21, 0.45, 1.33), (x + s * 0.235, 0.45, 1.33), 0.046, DARK(), 0.008))
    cyl((x - 0.24, 0.54, 1.46), (x + 0.24, 0.54, 1.46), 0.046, f, 0.006)
    sides(lambda s: cyl((x + s * 0.24, 0.54, 1.46), (x + s * 0.262, 0.54, 1.46), 0.050, DARK(), 0.008))
    tube([(x, 0.60, 1.36), (x, 0.55, 1.46)], 0.05, f)

    def arm(s):
        tube([(x + s * 0.10, 0.54, 1.47), (x + s * 0.17, 0.40, 1.56), (x + s * 0.42, -0.12, 1.86), (x + s * 0.46, -0.27, 2.02)], 0.036, f, 0.10)
        e = V((x + s * 0.465, -0.285, 2.035))
        cyl(e - V((s * 0.008, -0.02, 0.022)), e + V((s * 0.006, -0.02, 0.022)), 0.044, DARK(), 0.012)
        a, b = e + V((-s * 0.02, 0.01, 0.0)), e + V((-s * 0.31, 0.05, 0.035))
        cyl(a, b, 0.011, CHROME(), 0.001)
        d = (b - a).normalized()
        cyl(a + d * 0.045, a + d * 0.07, 0.027, CHROME(), 0.004)
        cyl(a + d * 0.07, b, 0.021, RUBBER(), 0.005)
        cyl(b, b + d * 0.03, 0.025, CHROME(), 0.006)
        # lever behind the pivot, its cable and wheels
        beam([(x + s * 0.17, 0.54, 1.46), (x + s * 0.17, 0.70, 1.36)], 0.05, 0.05, f, 0)
        wheel(x + s * 0.17, 0.72, 1.34, 0.062)
        cyl((x + s * 0.17, 0.77, 1.34), (x + s * 0.14, 0.72, 0.84), 0.004, DARK(), 0)
        wheel(x + s * 0.14, 0.68, 0.82, 0.060)
        cyl((x + s * 0.14, 0.62, 0.84), (x + s * 0.06, 0.62, 1.20), 0.004, DARK(), 0)
        box((x + s * 0.14, 0.68, 0.90), (0.012, 0.03, 0.10), CHROME(), 0.004)

    def wheel(wx, wy, wz, r):
        cyl((wx - 0.016, wy, wz), (wx + 0.016, wy, wz), r, DARK(), 0.006, 48)
        torus((wx + 0.017, wy, wz), r * 0.80, 0.004, STEEL(), (1, 0, 0))
        cyl((wx - 0.022, wy, wz), (wx + 0.022, wy, wz), 0.011, CHROME(), 0.002)
    sides(arm)
    cyl((x - 0.16, 0.66, 0.74), (x + 0.16, 0.66, 0.74), 0.024, f, 0.004)
    wheel(x + 0.075, 0.50, 1.18, 0.070)
    wheel(x + 0.075, 0.60, 0.52, 0.095)
    wheel(x + 0.075, 0.52, 0.27, 0.075)
    cyl((x + 0.075, 0.57, 1.18), (x + 0.075, 0.69, 0.52), 0.004, DARK(), 0)
    cyl((x + 0.075, 0.43, 1.18), (x + 0.075, 0.45, 0.27), 0.004, DARK(), 0)
    # thigh rollers
    pivot((x, -0.13, 0.74), (1, 0, 0), 0.045, 0.13)
    cyl((x - 0.12, -0.15, 0.74), (x + 0.12, -0.15, 0.74), 0.022, CHROME())
    beam([(x, -0.06, 0.74), (x, -0.15, 0.74)], 0.06, 0.06, DARK(), 0)
    for s in (-1, 1):
        c = V((x + s * 0.23, -0.15, 0.74))
        cyl(c - V((0.12, 0, 0)), c + V((0.12, 0, 0)), 0.082, VINYL(), 0.022)
        cyl(c + V((s * 0.115, 0, 0)), c + V((s * 0.126, 0, 0)), 0.052, DARK(), 0.006)
    # seat: narrower towards the column, on a parallel linkage
    pad((x, -0.42, 0.50), (0.40, 0.30, 0.10))
    pad((x, -0.25, 0.505), (0.25, 0.20, 0.085))
    box((x, -0.36, 0.435), (0.20, 0.34, 0.03), DARK(), 0.010)
    box((x, -0.27, 0.34), (0.05, 0.06, 0.18), DARK(), 0.012)
    for dz in (0.40, 0.24):
        for s in (-1, 1):
            beam([(x + s * 0.045, -0.10, dz - 0.05), (x + s * 0.045, -0.28, dz)], 0.022, 0.055, DARK(), 0)
        for q in ((-0.10, dz - 0.05), (-0.28, dz)):
            cyl((x - 0.075, q[0], q[1]), (x + 0.075, q[0], q[1]), 0.034, DARK(), 0.006)
            cyl((x - 0.080, q[0], q[1]), (x + 0.080, q[0], q[1]), 0.012, CHROME(), 0.002)
    beam([(x - 0.12, -0.42, 0.43), (x - 0.13, -0.40, 0.39), (x - 0.06, -0.30, 0.18)], 0.03, 0.018, DARK(), 0.04)


@model("m-back")
def back_ext():
    """back extension: seat, one thick roller behind the shoulders, foot platform in front"""
    lf(-0.78, 0.70)
    f = FRAME()
    seat(0, -0.06, 0.56, 0.46, 0.36, -4)
    pad((0, 0.17, 0.78), (0.36, 0.08, 0.26), rot(z=180))
    beam([(0, 0.26, 0.08), (0, 0.26, 0.80)], 0.08, 0.07, f)
    roller((0, 0.20, 1.18), 0.46, 0.085)

    def arm(s):
        pivot((s * 0.31, 0.04, 0.66), w=0.07, r=0.085)
        beam([(s * 0.31, 0.04, 0.66), (s * 0.31, 0.20, 1.18)], 0.05, 0.07, f, 0)
        cyl((s * 0.24, 0.20, 1.18), (s * 0.32, 0.20, 1.18), 0.02, CHROME())
        grip((s * 0.34, -0.20, 0.66), (s * 0.34, -0.04, 0.66), 0.019)
    sides(arm)
    tread((0, -0.66, 0.30), (0.56, 0.36, 0.03), rot(x=38))


@model("m-legp")
def arc_legpress():
    """seated leg press: reclined seat on an arc, a big upright foot plate in front of the stack"""
    lf(-0.98, 0.92, 0.66, spine=False)
    f = FRAME()
    sides(lambda s: beam([(s * 0.20, -0.98, 0.06), (s * 0.20, 0.90, 0.06)], 0.08, 0.08, f, 0))
    pad((0, -0.34, 0.44), (0.48, 0.42, 0.09), rot(x=12))
    pad((0, -0.70, 0.78), (0.46, 0.09, 0.70), rot(z=180) @ rot(x=-32))
    pad((0, -0.93, 1.10), (0.28, 0.08, 0.17), rot(z=180) @ rot(x=-32))
    beam([(0, -0.62, 0.10), (0, -0.62, 0.52)], 0.16, 0.12, f, 0)
    sides(lambda s: beam([(s * 0.27, -0.66, 0.50), (s * 0.27, -0.20, 0.20), (s * 0.27, 0.36, 0.14)], 0.045, 0.09, f, 0.3))
    sides(lambda s: grip((s * 0.32, -0.52, 0.50), (s * 0.32, -0.30, 0.50), 0.02))
    beam([(0, 0.58, 0.08), (0, 0.58, 0.70), (0, 0.50, 0.80)], 0.12, 0.08, f, 0.05)
    tread((0, 0.46, 0.80), (0.70, 0.035, 0.66), rot(x=-8))
    box((0, 0.51, 0.80), (0.5, 0.05, 0.4), f, 0.02, rot(x=-8))


def side_stack(s=1, y=0.10):
    """leg machines carry the stack beside the seat"""
    f = FRAME()
    beam([(0, -0.55, 0.06), (0, 0.48, 0.06)], 0.11, 0.09, f, 0)
    beam([(-s * 0.34, 0.48, 0.06), (s * 0.56, 0.48, 0.06)], 0.09, 0.08, f, 0)
    beam([(-s * 0.34, -0.50, 0.06), (s * 0.56, -0.50, 0.06)], 0.09, 0.08, f, 0)
    for x in (-s * 0.32,):
        foot((x, 0.48)); foot((x, -0.50))
    tower((s * 0.60, y), 0.56, 0.24, 1.38, face=s, along="y")


@model("m-ext")
def leg_ext():
    side_stack(1)
    f = FRAME()
    seat(0, -0.06, 0.60, 0.44, 0.50, 4)
    back(0, 0.27, 0.98, 0.40, 0.66, 14)
    beam([(0, 0.42, 0.08), (0, 0.40, 0.95)], 0.09, 0.07, f, 0)
    sides(lambda s: grip((s * 0.28, -0.12, 0.60), (s * 0.28, 0.08, 0.60), 0.019))
    pivot((0.27, -0.34, 0.56), w=0.10, r=0.10)
    beam([(0.27, -0.34, 0.56), (0.27, -0.56, 0.24)], 0.05, 0.07, f, 0)
    cyl((0.27, -0.56, 0.24), (-0.2, -0.56, 0.24), 0.02, CHROME())
    roller((0, -0.56, 0.24), 0.40, 0.07)


@model("m-scurl", az=38)
def seated_curl():
    side_stack(-1)
    f = FRAME()
    seat(0, 0.02, 0.62, 0.44, 0.42, 4)
    back(0, 0.30, 1.00, 0.40, 0.66, 16)
    beam([(0, 0.44, 0.08), (0, 0.42, 0.95)], 0.09, 0.07, f, 0)
    roller((0, -0.30, 0.80), 0.42, 0.075)                                     # holds the thighs down
    beam([(0.27, -0.10, 0.52), (0.27, -0.30, 0.80)], 0.05, 0.05, f, 0)
    cyl((0.27, -0.30, 0.80), (0.2, -0.30, 0.80), 0.02, CHROME())
    grip((0.27, -0.30, 0.82), (0.27, -0.42, 0.98), 0.019)
    pivot((-0.27, -0.22, 0.60), w=0.10, r=0.10)
    beam([(-0.27, -0.22, 0.60), (-0.27, -0.92, 0.56)], 0.05, 0.07, f, 0)
    cyl((-0.27, -0.92, 0.56), (0.2, -0.92, 0.56), 0.02, CHROME())
    roller((0, -0.92, 0.56), 0.40, 0.07)


@model("m-pcurl")
def prone_curl():
    """lying leg curl: long bench with a hump, head towards the stack, roller above the heels"""
    lf(-0.62, 0.86)
    f = FRAME()
    pad((0, 0.30, 0.70), (0.42, 0.66, 0.09), rot(x=-9))
    pad((0, -0.24, 0.68), (0.42, 0.48, 0.09), rot(x=12))
    for y in (0.40, -0.28):
        beam([(0, y, 0.08), (0, y, 0.62)], 0.09, 0.08, f, 0)
    sides(lambda s: pad((s * 0.32, 0.36, 0.56), (0.12, 0.30, 0.06)))
    sides(lambda s: beam([(0, 0.36, 0.48), (s * 0.32, 0.36, 0.50)], 0.05, 0.05, f, 0))
    sides(lambda s: grip((s * 0.32, 0.54, 0.56), (s * 0.32, 0.60, 0.68), 0.019))

    def arm(s):
        pivot((s * 0.27, -0.46, 0.60), w=0.07, r=0.085)
        beam([(s * 0.27, -0.46, 0.60), (s * 0.27, -0.84, 0.72)], 0.045, 0.07, f, 0)
    sides(arm)
    beam([(-0.27, -0.46, 0.58), (0.27, -0.46, 0.58)], 0.05, 0.05, f, 0)
    cyl((-0.27, -0.84, 0.76), (0.27, -0.84, 0.76), 0.018, CHROME())
    roller((0, -0.84, 0.76), 0.40, 0.075)


@model("m-bic")
def biceps():
    """preacher curl: wide sloped arm pad, two handles that swing over it; the person faces the stack"""
    lf(-0.60, 0.74)
    f = FRAME()
    seat(0, -0.36, 0.50, 0.42, 0.36, 0)
    pad((0, 0.06, 0.88), (0.68, 0.40, 0.09), rot(x=-36))
    beam([(0, 0.12, 0.08), (0, 0.12, 0.84)], 0.10, 0.08, f, 0)

    def arm(s):
        pivot((s * 0.41, 0.04, 0.84), w=0.08, r=0.08)
        beam([(s * 0.41, 0.04, 0.84), (s * 0.41, 0.36, 0.98)], 0.05, 0.07, f, 0)
        tube([(s * 0.41, 0.36, 0.98), (s * 0.40, 0.44, 1.02), (s * 0.14, 0.44, 1.04)], 0.017, CHROME(), 0.06)
        grip((s * 0.32, 0.44, 1.025), (s * 0.14, 0.44, 1.04), 0.021)
    sides(arm)


@model("m-bicd")
def biceps_dep():
    """the same curl with one shared bar (Dependent)"""
    lf(-0.60, 0.74)
    f = FRAME()
    seat(0, -0.36, 0.50, 0.42, 0.36, 0)
    pad((0, 0.06, 0.88), (0.62, 0.40, 0.09), rot(x=-36))
    beam([(0, 0.12, 0.08), (0, 0.12, 0.84)], 0.10, 0.08, f, 0)
    pivot((0.38, 0.04, 0.84), w=0.10, r=0.10)
    beam([(0.38, 0.04, 0.84), (0.38, 0.36, 0.98)], 0.05, 0.07, f, 0)
    tube([(0.38, 0.36, 0.98), (0.36, 0.45, 1.02), (0.10, 0.40, 1.03), (-0.10, 0.40, 1.03), (-0.36, 0.45, 1.02)], 0.017, CHROME(), 0.05)
    sides(lambda s: grip((s * 0.33, 0.442, 1.02), (s * 0.15, 0.41, 1.03), 0.021))


@model("m-tri")
def triceps():
    """triceps extension: back rest, two narrow elbow pads in front, handles that press down and away"""
    side_stack(1, 0.14)
    f = FRAME()
    seat(0, 0.06, 0.52, 0.42, 0.38, 3)
    back(0, 0.32, 0.94, 0.36, 0.62, 6)
    beam([(0, 0.44, 0.08), (0, 0.44, 0.92)], 0.09, 0.07, f, 0)
    beam([(0, -0.40, 0.08), (0, -0.40, 0.86)], 0.09, 0.08, f, 0)
    beam([(-0.22, -0.40, 0.88), (0.22, -0.40, 0.88)], 0.06, 0.05, f, 0)

    def arm(s):
        pad((s * 0.17, -0.30, 0.96), (0.20, 0.34, 0.08), rot(x=-16))
        pivot((s * 0.33, -0.34, 0.98), w=0.07, r=0.075)
        beam([(s * 0.33, -0.34, 0.98), (s * 0.33, -0.18, 1.30)], 0.045, 0.06, f, 0)
        grip((s * 0.33, -0.16, 1.32), (s * 0.13, -0.12, 1.36), 0.023)
    sides(arm)


@model("m-tpress")
def triceps_press():
    """seated dip: two long levers beside the hips"""
    lf()
    f = FRAME()
    seat(0, -0.08, 0.48, 0.44, 0.42, 5)
    back(0, 0.20, 0.90, 0.38, 0.70, 8)
    beam([(0, 0.32, 0.08), (0, 0.32, 1.0)], 0.09, 0.07, f)

    def arm(s):
        beam([(s * 0.1, 0.46, 0.92), (s * 0.40, 0.46, 0.92)], 0.07, 0.07, f, 0)
        pivot((s * 0.40, 0.46, 0.92), w=0.11, r=0.075)
        beam([(s * 0.40, 0.46, 0.92), (s * 0.40, 0.05, 0.86), (s * 0.40, -0.30, 0.86)], 0.055, 0.075, f, 0.2)
        grip((s * 0.40, -0.31, 0.86), (s * 0.40, -0.50, 0.86), 0.024)
        grip((s * 0.36, -0.24, 0.86), (s * 0.25, -0.24, 0.86), 0.02)
    sides(arm)
    beam([(0, -0.30, 0.08), (0, -0.40, 0.70)], 0.05, 0.05, f, 0)
    roller((0, -0.40, 0.72), 0.40, 0.06)


@model("m-abd")
def crunch():
    """crunch: pads and handles come over the shoulders, feet behind rollers"""
    lf(-0.66, 0.66)
    f = FRAME()
    seat(0, -0.04, 0.52, 0.42, 0.38, 6)
    back(0, 0.20, 0.82, 0.34, 0.42, 4)
    beam([(0, 0.30, 0.08), (0, 0.30, 1.0)], 0.09, 0.07, f)
    beam([(-0.26, 0.32, 1.02), (0.26, 0.32, 1.02)], 0.07, 0.07, f, 0)

    def arm(s):
        pivot((s * 0.29, 0.32, 1.02), w=0.08, r=0.08)
        beam([(s * 0.29, 0.32, 1.02), (s * 0.29, 0.26, 1.52), (s * 0.17, 0.06, 1.50)], 0.05, 0.06, f, 0.14)
        pad((s * 0.15, 0.04, 1.34), (0.16, 0.09, 0.30), rot(z=180) @ rot(x=14))
        grip((s * 0.24, 0.00, 1.50), (s * 0.24, -0.02, 1.32), 0.02)
        roller((s * 0.16, -0.50, 0.30), 0.20, 0.06)
    sides(arm)
    cyl((-0.06, -0.50, 0.30), (0.06, -0.50, 0.30), 0.02, CHROME())
    beam([(0, -0.50, 0.08), (0, -0.50, 0.30)], 0.05, 0.05, f, 0)


@model("m-glute")
def glute():
    """glute kickback: standing on a plate, chest pad and elbows in front, one foot pushes the lever back"""
    lf(-0.72, 0.78)
    f = FRAME()
    tread((0.15, -0.22, 0.14), (0.26, 0.66, 0.03))
    pad((0, 0.26, 1.02), (0.36, 0.46, 0.09), rot(x=14))
    beam([(0, 0.34, 0.08), (0, 0.34, 0.96)], 0.10, 0.08, f, 0)

    def arm(s):
        pad((s * 0.27, 0.36, 1.00), (0.12, 0.30, 0.06), rot(x=8))
        grip((s * 0.27, 0.52, 1.02), (s * 0.25, 0.56, 1.18), 0.02)
    sides(arm)
    beam([(-0.27, 0.36, 0.93), (0.27, 0.36, 0.93)], 0.05, 0.05, f, 0)
    pivot((-0.30, 0.14, 0.80), w=0.09, r=0.10)
    beam([(0, 0.34, 0.80), (-0.30, 0.14, 0.80)], 0.06, 0.06, f, 0)
    beam([(-0.33, 0.14, 0.80), (-0.33, -0.44, 0.42)], 0.05, 0.08, f, 0)
    tread((-0.20, -0.50, 0.42), (0.26, 0.04, 0.28), rot(x=-14))


def hips(inner):
    """hip adduction (pads inside, legs apart) and abduction (pads outside, legs together)"""
    lf(-0.50, 0.64, 0.5)
    f = FRAME()
    seat(0, -0.02, 0.54, 0.44, 0.40, 6)
    back(0, 0.26, 0.94, 0.38, 0.68, 18)
    beam([(0, 0.38, 0.08), (0, 0.38, 0.92)], 0.09, 0.07, f)
    a = math.radians(38 if inner else 12)

    def leg(s):
        p = V((s * 0.13, -0.24, 0.50))
        d = V((s * math.sin(a), -math.cos(a), 0))
        n = V((s * math.cos(a), math.sin(a), 0))
        pivot(p - V((0, 0, 0.05)), (0, 0, 1), 0.075, 0.12)
        beam([p, p + d * 0.62, p + d * 0.66 + V((0, 0, -0.26))], 0.06, 0.07, f, 0.08)
        k = -1 if inner else 1
        for t, h in ((0.26, 0.24), (0.52, 0.20)):
            c = p + d * t + n * k * 0.11 + V((0, 0, 0.14))
            pad(c, (0.075, 0.22, h * 0.8), rot(z=math.degrees(s * a)))
            beam([p + d * t, p + d * t + n * k * 0.08, p + d * t + n * k * 0.08 + V((0, 0, 0.12))], 0.035, 0.035, f, 0.03)
        q = p + d * 0.68 + V((0, 0, -0.28))
        tread(q, (0.14, 0.24, 0.025), rot(z=math.degrees(s * a)) @ rot(x=24))
        grip((s * 0.27, -0.10, 0.62), (s * 0.27, 0.08, 0.62), 0.019)
    sides(leg)


@model("m-had")
def adductor():
    hips(True)


@model("m-habd")
def abductor():
    hips(False)


@model("m-torso")
def torso():
    """torso rotation: round turntable, kneeling pads turned away from the chest pad"""
    lf(-0.62, 0.72, spine=True)
    f = FRAME()
    cyl((0, -0.22, 0.10), (0, -0.22, 0.17), 0.36, DARK(), 0.02, 72)
    torus((0, -0.22, 0.17), 0.34, 0.012, CHROME())
    R = rot(z=34)
    O = Matrix.Translation((0, -0.22, 0)) @ R
    pad(O @ V((0, 0.02, 0.50)), (0.44, 0.40, 0.09), R)
    beam([(0, -0.22, 0.16), (0, -0.22, 0.46)], 0.10, 0.10, f, 0)
    for s in (-1, 1):
        pad(O @ V((s * 0.26, -0.12, 0.62)), (0.08, 0.30, 0.18), R)
    pad((0, 0.20, 1.04), (0.36, 0.09, 0.40), rot(z=180))
    beam([(0, 0.34, 0.08), (0, 0.34, 1.02)], 0.09, 0.08, f, 0)
    beam([(0, 0.34, 1.02), (0, 0.24, 1.02)], 0.08, 0.08, f, 0)

    def arm(s):
        tube([(s * 0.10, 0.30, 1.12), (s * 0.34, 0.26, 1.14), (s * 0.40, 0.00, 1.14)], 0.02, CHROME(), 0.1)
        roller((s * 0.40, -0.02, 1.14), 0.22, 0.05, "y")
        grip((s * 0.40, 0.04, 1.16), (s * 0.40, 0.04, 1.32), 0.02)
    sides(arm)


# ================= Hammer Strength: plates on horns, light grey frame, no stack =================
@model("hs-incl")
def hs_incl():
    hs_press(tilt=28, by=0.24, bz=0.88, hand=(0.44, -0.24, 1.14), horn_at=(0.62, 0.16, 1.30), top=1.72, blen=0.80)


@model("hs-super")
def hs_super():
    hs_press(tilt=42, by=0.30, bz=0.82, hand=(0.40, -0.10, 1.26), horn_at=(0.62, 0.24, 1.42), top=1.82, blen=0.86, n=2, rear=True)


@model("hs-decl")
def hs_decl():
    hs_press(tilt=2, seat_z=0.60, by=0.14, bz=1.00, hand=(0.44, -0.44, 0.84), horn_at=(0.62, 0.02, 1.06), top=1.60, blen=0.70, n=3)


@model("hs-shp", az=-122, el=20)
def hs_shp():
    """shoulder press, after the drawing on the machine's sticker (catalogue: 132 × 152 × 185 cm): the person lies back and
    faces the mast, the arms hang from its top, the handles are beside the ears"""
    f = FRAMEH()
    P = lambda x, y, z: V((x, y - 0.63, z))           # y from the head end of the base, as measured on the drawing
    beam([P(0, 0.06, 0.05), P(0, 1.30, 0.05)], 0.09, 0.08, f, 0)
    for y, w in ((0.30, 0.38), (1.27, 0.24)):          # 3 mm lower: faces lying in one plane render black
        beam([P(-w, y, 0.047), P(w, y, 0.047)], 0.08, 0.08, f, 0)
        sides(lambda s: foot(P(s * w, y, 0)))
    bent([P(0, 1.27, 0.06), P(0, 1.27, 1.40), P(0, 0.92, 1.83)], 0.10, 0.09, f, 0.18)
    beam([P(-0.35, 1.00, 1.74), P(0.35, 1.00, 1.74)], 0.08, 0.08, f, 0)
    # reclined bench on its own thin rail, the seat rises towards the knees
    beam([P(0, 0.00, 0.93), P(0, 0.78, 0.08)], 0.06, 0.05, f, 0)
    beam([P(0, 0.25, 0.64), P(0, 0.20, 0.08)], 0.05, 0.05, f, 0)
    pad(P(0, 0.29, 0.74), (0.34, 0.09, 0.86), rot(x=42.5))
    beam([P(0, 0.62, 0.24), P(0, 0.84, 0.34)], 0.06, 0.06, f, 0)
    pad(P(0, 0.80, 0.39), (0.40, 0.38, 0.09), rot(x=22))

    def side(s):
        bent([P(s * 0.34, 0.32, 0.07), P(s * 0.32, 0.95, 0.88), P(s * 0.32, 0.79, 1.21)], 0.07, 0.075, f, 0.18)
        beam([P(s * 0.32, 1.09, 1.62), P(s * 0.32, 0.63, 1.10)], 0.06, 0.065, f, 0)       # fixed: the arm rests on its end
        pivot(P(s * 0.40, 1.00, 1.74), w=0.14, mat=STEEL())
        beam([P(s * 0.44, 1.00, 1.74), P(s * 0.47, 0.55, 1.22), P(s * 0.47, 0.41, 1.04)], 0.065, 0.075, f, 0.1)
        horn(P(s * 0.50, 0.55, 1.22), (s, 0, 0), 2, length=0.25)
        grip(P(s * 0.46, 0.41, 1.04), P(s * 0.27, 0.37, 1.03), 0.021)
        grip(P(s * 0.46, 0.42, 1.03), P(s * 0.45, 0.55, 0.95), 0.021)
    sides(side)


def hs_pull(hand, horn_at, top=1.95, thigh=True, chest=False, wide=False, n=2, sy=-0.16, lean=0):
    """pulldowns and rows: the person faces the mast"""
    f = FRAMEH()
    hs_frame(0.86, 0.70, -0.52, top)
    seat(0, sy, 0.50, 0.40, 0.38, 0, f)
    beam([(0, 0.20, 0.07), (0, 0.20, 0.72)], 0.07, 0.07, f, 0)
    if thigh:
        cyl((-0.10, 0.12, 0.74), (0.10, 0.12, 0.74), 0.02, CHROME())
        sides(lambda s: roller((s * 0.18, 0.12, 0.74), 0.22, 0.065))
    if chest:
        beam([(0, 0.20, 0.70), (0, 0.20, 0.96)], 0.07, 0.07, f, 0)
        pad((0, 0.12, 1.02), (0.28, 0.09, 0.40), rot(z=180) @ rot(x=-lean))
    hx, hy, hz = hand

    def arm(s):
        p = V((s * 0.30, 0.46, top))
        pivot(p, w=0.16, mat=STEEL())
        beam([p, (s * (hx + 0.06), 0.40, top - 0.02), (s * (hx + 0.06), hy + 0.10, hz + 0.10), (s * (hx + 0.06), hy, hz)], 0.06, 0.07, f, 0.12)
        beam([(s * 0.36, 0.46, top), (s * horn_at[0], horn_at[1], horn_at[2])], 0.06, 0.07, f, 0)
        horn((s * (horn_at[0] + 0.03), horn_at[1], horn_at[2]), (s, 0, 0), n)
        if wide:
            grip((s * (hx + 0.12), hy, hz - 0.03), (s * (hx - 0.12), hy - 0.02, hz + 0.05), 0.021)
        else:
            grip((s * (hx + 0.06), hy, hz), (s * (hx - 0.14), hy, hz), 0.021)
            grip((s * (hx + 0.06), hy, hz), (s * (hx + 0.06), hy - 0.03, hz - 0.20), 0.021)
    sides(arm)


@model("hs-wpull")
def hs_wpull():
    hs_pull((0.56, -0.12, 1.66), (0.44, 0.78, 1.56), wide=True)


@model("hs-flat")
def hs_flat():
    hs_pull((0.26, -0.06, 1.62), (0.42, 0.80, 1.60), top=1.98)


@model("hs-hrow", az=-50, el=19)
def hs_hrow():
    """high row, after the drawing on the machine's sticker (catalogue: 163 × 145 × 201 cm): the person sits with the back to
    the mast and faces the chest pad; two long levers reach over the head, the plates hang behind the mast"""
    f = FRAMEH()
    P = lambda x, y, z: V((x, y - 0.91, z))           # y from the front end of the base, as measured on the drawing
    beam([P(0, 0.02, 0.05), P(0, 0.92, 0.05)], 0.08, 0.07, f, 0)
    for y, w in ((0.05, 0.24), (0.88, 0.34), (1.59, 0.34)):          # 3 mm lower: faces lying in one plane render black
        beam([P(-w, y, 0.047), P(w, y, 0.047)], 0.08, 0.07, f, 0)
    sides(lambda s: foot(P(s * 0.24, 0.05, 0)))
    # one bent tube carries the chest pad and the thigh rollers
    bent([P(0, 0.10, 0.06), P(0, 0.10, 1.03), P(0, 0.46, 1.03), P(0, 0.46, 0.06)], 0.05, 0.05, f, 0.10)
    pad(P(0, 0.535, 0.87), (0.30, 0.09, 0.40))
    beam([P(0, 0.04, 0.68), P(0, 0.38, 0.68)], 0.04, 0.04, CHROME(), 0)
    cyl(P(-0.12, 0.38, 0.66), P(0.12, 0.38, 0.66), 0.018, CHROME())
    sides(lambda s: roller(P(s * 0.17, 0.38, 0.66), 0.20, 0.06))
    seat(0, 0.77 - 0.91, 0.49, 0.40, 0.34, 0, f)

    def side(s):
        beam([P(s * 0.34, 0.83, 0.05), P(s * 0.34, 1.64, 0.05)], 0.08, 0.07, f, 0)
        foot(P(s * 0.34, 1.60, 0)); foot(P(s * 0.34, 0.87, 0))
        bent([P(s * 0.34, 0.89, 0.06), P(s * 0.32, 1.20, 0.94), P(s * 0.31, 1.05, 1.53), P(s * 0.31, 1.05, 1.86)], 0.07, 0.075, f, 0.12)
        bent([P(s * 0.34, 1.46, 0.06), P(s * 0.33, 1.46, 1.26), P(s * 0.31, 1.06, 1.52)], 0.07, 0.075, f, 0.16)
        for z in (0.41, 0.79):                        # storage for spare plates
            cyl(P(s * 0.36, 1.46, z), P(s * 0.58, 1.46, z + 0.01), 0.024, CHROME(), 0.004)
        pivot(P(s * 0.37, 1.05, 1.77), w=0.16, mat=STEEL())
        beam([P(s * 0.36, 0.02, 1.72), P(s * 0.42, 1.51, 1.985)], 0.06, 0.07, f, 0)       # lever over the head
        beam([P(s * 0.41, 0.93, 1.85), P(s * 0.43, 1.62, 1.395)], 0.06, 0.07, f, 0)       # weight arm
        beam([P(s * 0.42, 1.45, 1.96), P(s * 0.425, 1.41, 1.55)], 0.045, 0.05, f, 0)
        horn(P(s * 0.46, 1.60, 1.41), (s, 0, 0), 1)
        tube([P(s * 0.36, 0.09, 1.70), P(s * 0.36, 0.11, 1.56), P(s * 0.34, 0.16, 1.55)], 0.016, CHROME(), 0.04)
        grip(P(s * 0.35, 0.12, 1.555), P(s * 0.27, 0.30, 1.61), 0.021)
    sides(side)
    beam([P(-0.31, 1.05, 1.62), P(0.31, 1.05, 1.62)], 0.07, 0.07, f, 0)


@model("hs-row")
def hs_row():
    hs_pull((0.32, 0.30, 1.00), (0.46, 0.76, 1.06), top=1.60, thigh=False, chest=True, sy=-0.26)


@model("hs-lrow")
def hs_lrow():
    hs_pull((0.30, 0.36, 0.76), (0.48, 0.86, 1.18), top=1.42, thigh=False, chest=True, sy=-0.26, lean=-8, n=3)
    tread((0, 0.28, 0.24), (0.62, 0.035, 0.26), rot(x=-24))


@model("hs-legp")
def hs_iso_legpress():
    """iso-lateral leg press: two independent foot plates, seat upright"""
    f = FRAMEH()
    beam([(-0.50, 0.80, 0.05), (0.50, 0.80, 0.05)], 0.08, 0.08, f, 0)
    beam([(-0.40, -0.80, 0.05), (0.40, -0.80, 0.05)], 0.08, 0.08, f, 0)
    beam([(0, -0.80, 0.05), (0, 0.80, 0.05)], 0.10, 0.08, f, 0)
    sides(lambda s: (foot((s * 0.5, 0.8)), foot((s * 0.4, -0.8))))
    pad((0, -0.34, 0.46), (0.46, 0.42, 0.09), rot(x=10))
    pad((0, -0.70, 0.78), (0.44, 0.09, 0.68), rot(z=180) @ rot(x=-28))
    beam([(0, -0.50, 0.08), (0, -0.50, 0.42)], 0.12, 0.10, f, 0)
    beam([(0, -0.78, 0.08), (0, -0.76, 0.66)], 0.08, 0.08, f, 0)
    sides(lambda s: grip((s * 0.31, -0.44, 0.46), (s * 0.31, -0.22, 0.46), 0.02))
    beam([(0, 0.66, 0.08), (0, 0.66, 1.40)], 0.10, 0.10, f, 0)
    beam([(-0.36, 0.66, 1.40), (0.36, 0.66, 1.40)], 0.09, 0.09, f, 0)

    def leg(s):
        pivot((s * 0.28, 0.66, 1.40), w=0.16, mat=STEEL())
        beam([(s * 0.28, 0.66, 1.40), (s * 0.24, 0.40, 0.90)], 0.06, 0.08, f, 0)
        tread((s * 0.21, 0.34, 0.80), (0.34, 0.035, 0.46), rot(x=-14))
        beam([(s * 0.26, 0.50, 1.08), (s * 0.52, 0.56, 1.02)], 0.06, 0.07, f, 0)
        horn((s * 0.50, 0.56, 1.02), (s, 0, 0), 3, length=0.30)
    sides(leg)


@model("hack")
def hack():
    """hack squat: back pad with shoulder pads on inclined rails, foot plate at the bottom"""
    f = FRAMEH()
    for s in (-1, 1):
        beam([(s * 0.40, -0.92, 0.05), (s * 0.40, 1.02, 0.05)], 0.08, 0.08, f, 0)
        beam([(s * 0.38, 1.00, 0.05), (s * 0.36, 1.00, 1.42)], 0.075, 0.075, f, 0)
        beam([(s * 0.32, -0.60, 0.16), (s * 0.32, 1.02, 1.42)], 0.05, 0.06, f, 0)
        cyl((s * 0.25, -0.50, 0.32), (s * 0.25, 0.94, 1.44), 0.018, CHROME())
        foot((s * 0.40, -0.90)); foot((s * 0.40, 1.0))
    for y, z in ((1.0, 0.05), (1.0, 1.40), (-0.55, 0.12)):
        beam([(-0.38, y, z), (0.38, y, z)], 0.075, 0.075, f, 0)
    tread((0, -0.70, 0.24), (0.76, 0.46, 0.035), rot(x=-24))
    pad((0, 0.02, 0.86), (0.36, 0.09, 0.90), rot(z=180) @ rot(x=52))
    pad((0, 0.44, 1.18), (0.26, 0.08, 0.16), rot(z=180) @ rot(x=52))

    def side(s):
        pad((s * 0.17, 0.20, 1.16), (0.14, 0.22, 0.09), rot(x=38))
        tube([(s * 0.24, 0.30, 1.06), (s * 0.30, 0.10, 1.22), (s * 0.30, -0.06, 1.14)], 0.017, CHROME(), 0.06)
        grip((s * 0.30, 0.04, 1.19), (s * 0.30, -0.08, 1.13), 0.021)
        beam([(s * 0.10, 0.22, 0.86), (s * 0.44, 0.22, 0.86)], 0.07, 0.07, f, 0)
        horn((s * 0.43, 0.22, 0.86), (s, 0, 0), 2, length=0.28)
    sides(side)


@model("hs-vsquat")
def vsquat():
    """V-squat: standing under a shoulder yoke at the end of two long levers, plates near the pivot"""
    f = FRAMEH()
    for s in (-1, 1):
        beam([(s * 0.40, -0.98, 0.05), (s * 0.40, 1.16, 0.05)], 0.08, 0.08, f, 0)
        beam([(s * 0.38, 1.10, 0.05), (s * 0.34, 1.00, 1.24)], 0.08, 0.08, f, 0)
        pivot((s * 0.34, 1.00, 1.24), w=0.12, mat=STEEL(), r=0.07)
        beam([(s * 0.34, 1.00, 1.24), (s * 0.34, 0.20, 1.56), (s * 0.30, -0.44, 1.62)], 0.065, 0.09, f, 0.2)
        beam([(s * 0.34, 0.58, 1.41), (s * 0.44, 0.58, 1.41)], 0.07, 0.07, f, 0)
        horn((s * 0.43, 0.58, 1.41), (s, 0, 0), 2, length=0.28)
        pad((s * 0.16, -0.42, 1.54), (0.15, 0.34, 0.10), rot(x=4))
        tube([(s * 0.28, -0.52, 1.60), (s * 0.28, -0.72, 1.56), (s * 0.28, -0.74, 1.40)], 0.017, CHROME(), 0.05)
        grip((s * 0.28, -0.735, 1.50), (s * 0.28, -0.74, 1.38), 0.021)
        foot((s * 0.40, -0.95)); foot((s * 0.40, 1.12))
        cyl((s * 0.40, 0.10, 0.09), (s * 0.40, 0.10, 0.86), 0.02, STEEL())
    beam([(-0.32, -0.12, 1.60), (0.32, -0.12, 1.60)], 0.07, 0.07, f, 0)
    pad((0, -0.24, 1.18), (0.34, 0.09, 0.72), rot(z=180) @ rot(x=-6))
    beam([(0, -0.14, 1.60), (0, -0.16, 0.92)], 0.07, 0.05, f, 0)
    beam([(-0.38, 1.12, 0.05), (0.38, 1.12, 0.05)], 0.08, 0.08, f, 0)
    tread((0, -0.66, 0.16), (0.78, 0.60, 0.035), rot(x=-10))


@model("hs-gdrive")
def glute_drive():
    """glute drive: shoulders on a low bench, belt pad over the hips, foot plate, plates beside the hips"""
    f = FRAMEH()
    for s in (-1, 1):
        beam([(s * 0.30, -0.98, 0.05), (s * 0.30, 0.98, 0.05)], 0.08, 0.08, f, 0)
        foot((s * 0.30, -0.95)); foot((s * 0.30, 0.95))
    for y in (-0.94, 0.94, 0.30):
        beam([(-0.30, y, 0.05), (0.30, y, 0.05)], 0.07, 0.07, f, 0)
    pad((0, 0.62, 0.42), (0.62, 0.30, 0.12), rot(x=-8))
    sides(lambda s: beam([(s * 0.20, 0.64, 0.06), (s * 0.20, 0.64, 0.36)], 0.07, 0.07, f, 0))
    roller((0, 0.02, 0.46), 0.46, 0.085)
    cyl((-0.32, 0.02, 0.46), (0.32, 0.02, 0.46), 0.022, CHROME())

    def arm(s):
        beam([(s * 0.32, 0.90, 0.08), (s * 0.32, 0.90, 0.34)], 0.07, 0.07, f, 0)
        pivot((s * 0.32, 0.90, 0.36), w=0.10, mat=STEEL())
        beam([(s * 0.36, 0.90, 0.36), (s * 0.36, 0.02, 0.46), (s * 0.36, -0.22, 0.44)], 0.055, 0.08, f, 0.1)
        horn((s * 0.38, -0.16, 0.45), (s, 0, 0), 2, length=0.24)
    sides(arm)
    tread((0, -0.74, 0.12), (0.62, 0.42, 0.035), rot(x=-14))


@model("m-calf")
def calf():
    """seated calf raise: knee pads on a lever, one horn at its end, bar under the toes"""
    f = FRAMEH()
    beam([(0, -0.62, 0.05), (0, 0.66, 0.05)], 0.09, 0.08, f, 0)
    beam([(-0.30, 0.34, 0.05), (0.30, 0.34, 0.05)], 0.08, 0.08, f, 0)
    beam([(-0.24, -0.62, 0.05), (0.24, -0.62, 0.05)], 0.08, 0.08, f, 0)
    seat(0, -0.42, 0.50, 0.42, 0.34, 0, f)
    beam([(0, 0.34, 0.06), (0, 0.38, 0.62)], 0.08, 0.08, f, 0)
    pivot((0, 0.38, 0.64), w=0.14, mat=STEEL())
    sides(lambda s: beam([(s * 0.08, 0.38, 0.64), (s * 0.08, 0.02, 0.66)], 0.04, 0.07, f, 0))
    beam([(-0.30, 0.02, 0.64), (0.30, 0.02, 0.64)], 0.06, 0.05, f, 0)
    sides(lambda s: pad((s * 0.17, 0.02, 0.58), (0.26, 0.20, 0.10)))
    beam([(0, 0.10, 0.68), (0, -0.02, 0.92), (0, 0.16, 1.02)], 0.05, 0.05, f, 0.06)
    sides(lambda s: grip((0, 0.0, 0.92), (s * 0.20, -0.02, 0.92), 0.02))
    beam([(-0.12, 0.62, 0.70), (0.12, 0.62, 0.70)], 0.06, 0.06, f, 0)
    beam([(0, 0.38, 0.66), (0, 0.62, 0.70)], 0.06, 0.07, f, 0)
    sides(lambda s: horn((s * 0.11, 0.62, 0.70), (s, 0, 0), 2, length=0.24))
    tread((0, 0.12, 0.16), (0.60, 0.13, 0.03), rot(x=-14))


@model("hs-ab", az=-42, el=17)
def hs_ab(swivel=0):
    """Abdominal Oblique Crunch (PL-AB), sizes measured on the owner's product photo: two A-frames joined by a bail; between
    them hangs a cradle with the back pads and the tall handles; the seat with the shin rollers turns (swivel, degrees)
    for the obliques; the lever behind the cradle carries the plates (the photo does not show its horns)"""
    f = FRAMEH()
    bolt = lambda s, x, y, z: cyl((s * x, y, z), (s * (x + 0.008), y, z), 0.011, CHROME(), 0.003, 16)
    bar = lambda x, y, z, d=0.05, h=0.05: beam([(-x, y, z), (x, y, z)], d, h, f, 0)

    def frame(s):
        x = s * 0.496
        bent([(x, -0.50, 0.0375), (x, 0.385, 0.0375)], 0.04, 0.075, f, 0)
        bent([(x, 0.357, 0.03), (x, 0.357, 0.264), (x, -0.105, 0.947)], 0.037, 0.056, f, 0.12)
        bent([(x, -0.19, 0.04), (x, 0.162, 0.55)], 0.036, 0.056, f, 0)
        x = s * 0.536
        bent([(x, -0.087, 0.868), (x, -0.035, 1.125), (x, 0.297, 1.181)], 0.04, 0.075, f, 0.2)
        for y, z in ((-0.07, 0.90), (-0.05, 0.99)):
            bolt(s, 0.556, y, z)
        for y, z in ((0.13, 0.50), (0.19, 0.51), (-0.025, 0.27), (0.02, 0.34)):
            bolt(s, 0.516, y, z)
    sides(frame)
    bar(0.53, 0.272, 1.16, 0.045, 0.076)
    bar(0.48, -0.01, 0.31)
    bar(0.48, 0.15, 0.54, 0.05, 0.045)
    bar(0.48, 0.07, 0.46, 0.05, 0.045)

    # lever and cradle turn around the pivots at the top of the A-frames
    def arm(s):
        pivot((s * 0.43, -0.075, 0.93), w=0.15, mat=f, r=0.042)
        bent([(s * 0.444, -0.03, 0.885), (s * 0.444, 0.258, 1.05)], 0.036, 0.063, f, 0)
        o = bent([(0, s * 0.358, 1.0), (0, s * 0.358, 0.585), (0, s * 0.02, 0.365)], 0.054, 0.036, f, 0.09)     # hanging arm, bent in the plane across
        for v in o.data.vertices:
            x, y, z = v.co
            v.co = (y, x + 0.075 - 0.155 * (z - 0.365) / 0.635, z)
        horn((s * 0.21, 0.27, 1.04), (0, 1, 0), 1, 0.17, 0.26, 0.04)
    sides(arm)
    bar(0.43, 0.25, 1.04)
    beam([(-0.40, -0.01, 0.745), (-0.27, 0.11, 0.745), (0.27, 0.11, 0.745), (0.40, -0.01, 0.745)], 0.04, 0.054, f, 0.12)
    beam([(0, 0.096, 0.345), (0, 0.096, 0.90)], 0.06, 0.056, f, 0)
    box((0, 0.085, 0.362), (0.12, 0.09, 0.045), f, 0.01)
    for s in (-1, 1):
        slab([(-0.04, 0.545), (0.16, 0.54), (0.235, 0.60), (0.235, 0.645), (0.02, 0.665)], s * 0.044, 0.012, f, 0.015, 0.003)
        bolt(s, 0.05, 0.03, 0.62); bolt(s, 0.05, 0.19, 0.61)
    cyl((-0.06, 0.235, 0.61), (0.06, 0.235, 0.61), 0.016, RUBBER())
    bent([(0, 0.16, 0.60), (0, 0.16, 0.95), (0, 0.225, 1.12)], 0.036, 0.044, f, 0.1)
    tube([(0.018 * math.cos(t * 0.5), 0.212 + 0.028 * t / 220 + 0.018 * math.sin(t * 0.5), 0.63 + 0.30 * t / 220) for t in range(221)], 0.0032, CHROME(), 0)
    back(0, 0.036, 0.823, 0.255, 0.175, 5, 0.06)
    back(0, 0.146, 1.092, 0.245, 0.33, 22, 0.06)

    def handle(s):
        tube([(s * 0.05, 0.225, 1.02), (s * 0.088, 0.282, 1.275), (s * 0.177, 0.063, 1.527)], 0.0155, RUBBER(), 0.05)
    sides(handle)

    # the seat is wide in front and narrow behind; it sits on a turntable that carries the shin rollers along
    old = set(bpy.data.objects)
    pad((0, 0, 0), (0.56, 0.40, 0.072))
    for o in set(bpy.data.objects) - old:
        for v in o.data.vertices if o.type == "MESH" else o.data.splines[0].points:
            v.co.x *= 0.76 - 0.55 * v.co.y
        o.matrix_world = Matrix.Translation((0, -0.29, 0.69)) @ rot(x=-3) @ o.matrix_world
    box((0, -0.29, 0.652), (0.24, 0.24, 0.02), DARK(), 0.006, rot(x=-3))
    box((0, -0.34, 0.59), (0.15, 0.21, 0.12), DARK(), 0.015)
    beam([(0, -0.30, 0.575), (0, 0.10, 0.575)], 0.06, 0.055, f, 0)
    beam([(0, -0.50, 0.645), (0, -0.50, 0.345)], 0.05, 0.05, f, 0)
    beam([(0, -0.42, 0.60), (0, -0.51, 0.60)], 0.05, 0.05, f, 0)
    tube([(0.06, -0.40, 0.555), (0.16, -0.455, 0.55), (0.20, -0.455, 0.55)], 0.008, CHROME(), 0.03)
    grip((0.19, -0.455, 0.55), (0.265, -0.455, 0.55), 0.013, False)
    sides(lambda s: roller((s * 0.172, -0.515, 0.39), 0.25, 0.063))
    if swivel:
        M = Matrix.Translation((0, -0.128, 0)) @ rot(z=swivel) @ Matrix.Translation((0, 0.128, 0))
        for o in set(bpy.data.objects) - old:
            o.matrix_world = M @ o.matrix_world
    for o in list(bpy.data.objects):        # heights above are measured from the underside of the base, the feet lift it
        o.matrix_world = Matrix.Translation((0, 0, 0.018)) @ o.matrix_world
    sides(lambda s: [foot((s * 0.496, y), 0.14, 0.08) for y in (-0.47, 0.37)])


@model("lever")
def lever():
    """any plate-loaded machine: mast, seat, one pair of arms"""
    hs_press(tilt=6, hand=(0.40, -0.26, 0.92), horn_at=(0.56, 0.24, 1.30), top=1.50, blen=0.56, by=0.16, bz=0.86, n=1)


# ================= racks, benches, bars =================
def olybar(c, half=1.02, n=2, axis=(1, 0, 0), sizes=None, sleeve=0.30):
    c, d = V(c), V(axis)
    cyl(c - d * (half - sleeve), c + d * (half - sleeve), 0.0145, STEEL(), 0.002)
    for s in (-1, 1):
        a = c + d * s * (half - sleeve)
        cyl(a, c + d * s * half, 0.025, CHROME(), 0.004)
        cyl(a, a + d * s * 0.018, 0.038, CHROME(), 0.004)
        for i, r in enumerate(sizes or [0.225] * n):
            plate(a + d * s * (0.046 + i * 0.052), d, r)
        cyl(a + d * s * (0.075 + len(sizes or [0] * n) * 0.05), a + d * s * (0.10 + len(sizes or [0] * n) * 0.05), 0.04, DARK(), 0.005)


def holes(x, y, z0, z1, s=1):
    """the row of holes on the face of an upright"""
    z = z0
    while z < z1:
        cyl((x, y - 0.0385, z), (x, y - 0.0365, z), 0.012, DARK(), 0, 16)
        z += 0.075


@model("bench")
def bench():
    """olympic flat bench with uprights, a loaded bar and plate horns behind"""
    f = DARK()
    pad((0, -0.10, 0.42), (0.30, 1.24, 0.10))
    beam([(0, -0.66, 0.30), (0, 0.44, 0.30)], 0.07, 0.07, FRAMEH(), 0)
    beam([(0, -0.60, 0.05), (0, -0.60, 0.32)], 0.07, 0.07, FRAMEH(), 0)
    beam([(-0.26, -0.60, 0.05), (0.26, -0.60, 0.05)], 0.07, 0.07, FRAMEH(), 0)
    frame_uprights(0.44, 1.02, 0.96)
    olybar((0, 0.40, 1.01), 0.86, sizes=[0.225, 0.225], sleeve=0.24)


def frame_uprights(y, h, hook):
    f = FRAMEH()
    for s in (-1, 1):
        beam([(s * 0.52, y + 0.06, 0.05), (s * 0.52, y + 0.06, h + 0.10)], 0.075, 0.075, f, 0)
        beam([(s * 0.52, y - 0.34, 0.05), (s * 0.52, y + 0.34, 0.05)], 0.08, 0.08, f, 0)
        foot((s * 0.52, y - 0.32)); foot((s * 0.52, y + 0.32))
        box((s * 0.52, y - 0.02, hook), (0.06, 0.12, 0.03), STEEL(), 0.008)
        box((s * 0.52, y - 0.075, hook + 0.03), (0.06, 0.02, 0.09), STEEL(), 0.006)
    beam([(-0.52, y + 0.06, 0.30), (0.52, y + 0.06, 0.30)], 0.075, 0.075, f, 0)


@model("incl")
def incl():
    frame_uprights(0.52, 1.24, 1.18)
    pad((0, 0.12, 0.76), (0.30, 0.10, 0.84), rot(z=180) @ rot(x=38))
    pad((0, -0.36, 0.44), (0.32, 0.34, 0.10), rot(x=10))
    beam([(0, -0.52, 0.05), (0, -0.40, 0.38)], 0.07, 0.07, FRAMEH(), 0)
    beam([(0, -0.62, 0.05), (0, 0.56, 0.05)], 0.07, 0.07, FRAMEH(), 0)
    beam([(0, 0.40, 0.05), (0, 0.34, 0.92)], 0.07, 0.07, FRAMEH(), 0)
    beam([(-0.24, -0.62, 0.05), (0.24, -0.62, 0.05)], 0.07, 0.07, FRAMEH(), 0)
    olybar((0, 0.48, 1.23), 0.86, sizes=[0.225], sleeve=0.24)


@model("decl")
def decl():
    frame_uprights(0.46, 0.92, 0.86)
    pad((0, 0.02, 0.50), (0.30, 1.06, 0.10), rot(x=-13))
    beam([(0, 0.40, 0.05), (0, 0.40, 0.36)], 0.07, 0.07, FRAMEH(), 0)
    beam([(0, -0.52, 0.05), (0, -0.46, 0.56)], 0.07, 0.07, FRAMEH(), 0)
    beam([(-0.26, -0.56, 0.05), (0.26, -0.56, 0.05)], 0.07, 0.07, FRAMEH(), 0)
    beam([(0, -0.50, 0.50), (0, -0.70, 0.74)], 0.06, 0.06, FRAMEH(), 0)
    roller((0, -0.58, 0.72), 0.46, 0.065)
    roller((0, -0.80, 0.56), 0.46, 0.065)
    beam([(0, -0.62, 0.64), (0, -0.80, 0.56)], 0.05, 0.05, FRAMEH(), 0)
    olybar((0, 0.42, 0.91), 0.86, sizes=[0.225, 0.225], sleeve=0.24)


def studs(c, s, r, nx, ny):
    """foot plate with round corners and rubber studs; s: width, length, thickness"""
    M = Matrix.Translation(V(c)) @ (r or Matrix())
    x, y, t = s
    o = slab([(-y / 2, -x / 2), (y / 2, -x / 2), (y / 2, x / 2), (-y / 2, x / 2)], 0, t, _mat("plate", (0.15, 0.15, 0.148), 0, 0.55), 0.032, 0.008)
    o.matrix_world = M @ rot(y=90)
    for i in range(nx):
        for j in range(ny):
            p = V((((i + 0.5) / nx - 0.5) * (x - 0.012), ((j + 0.5) / ny - 0.5) * (y - 0.012), t / 2))
            cyl(M @ p, M @ (p + V((0, 0, 0.004))), 0.0095, _mat("stud", (0.07, 0.07, 0.07), 0, 0.6), 0.002, 14)


@model("legr", az=-50, el=15)
def leg_raise():
    """Life Fitness leg raise (117 × 84 × 163 cm) as it stands in the gym: black frame, half ball for the back, grey arm pads"""
    f, cover, cap = DARK(), _mat("cover", (0.21, 0.21, 0.205), 0, 0.5), _mat("cap", (0.10, 0.10, 0.10), 0, 0.5)
    out, up, c = V((0, -0.962, 0.275)), V((0, 0.275, 0.962)), V((0, 0.122, 1.225))      # the ball leans back a little

    def side(s):
        x, ax = s * 0.365, s * 0.29
        bent([(x, 0.57, 0.068), (x, -0.57, 0.068)], 0.10, 0.115, f, 0, 0.045)
        for y in (-0.578, 0.578):
            bent([(x, y - 0.007, 0.068), (x, y + 0.007, 0.068)], 0.094, 0.108, cap, 0, 0.042)
        bent([(x, -0.32, 0.102), (x, -0.565, 0.102)], 0.108, 0.062, cover, 0, 0.026)
        # upright like a swan neck, slimmer from the bend on, where it turns into the arm
        bent([(x, 0.145, 0.10), (s * 0.345, 0.09, 0.46), (s * 0.30, 0.01, 0.80), (ax, 0.01, 0.98), (ax, 0.055, 1.085), (ax, -0.19, 1.205), (ax, -0.42, 1.345), (ax, -0.62, 1.48)],
             0.066, 0.13, f, 0.13, 0.03, lambda t: 1 - 0.34 * min(1, max(0, (t - 0.50) / 0.16)))
        cyl((ax, -0.62, 1.48), (ax, -0.634, 1.489), 0.036, cap, 0.004)
        # hand grip through the end of the arm
        cyl((ax, -0.575, 1.385), (ax, -0.55, 1.48), 0.011, STEEL(), 0.003)
        cyl((ax, -0.552, 1.478), (ax, -0.545, 1.505), 0.021, CHROME(), 0.004)
        cyl((ax, -0.545, 1.505), (ax, -0.518, 1.612), 0.0195, RUBBER(), 0.006)
        cyl((ax, -0.518, 1.612), (ax, -0.5135, 1.63), 0.021, CHROME(), 0.004)
        # forearm pad on two brackets above the arm
        px = s * 0.258
        box((px, -0.258, 1.352), (0.115, 0.305, 0.085), GREYV(), 0.015, rot(x=-22), 4)
        for y, z in ((-0.17, 1.20), (-0.34, 1.30)):
            beam([(s * 0.282, y, z), (px, y, z + 0.09)], 0.03, 0.014, f, 0)
        # step on its own post
        beam([(x, -0.135, 0.11), (x, -0.125, 0.285)], 0.062, 0.056, f, 0)
        studs((s * 0.334, -0.10, 0.30), (0.15, 0.355, 0.026), None, 5, 12)
        for y in (0.22, 0.43):
            cyl((s * 0.413, y, 0.068), (s * 0.421, y, 0.068), 0.011, CHROME(), 0.003)
    sides(side)
    cyl((-0.36, 0.32, 0.09), (0.36, 0.32, 0.09), 0.027, f, 0)
    # half ball with its grooves on a round base, held by a plate between the uprights
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=64, ring_count=32)
    o = bpy.context.object
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.01], context="VERTS"); bm.to_mesh(o.data); bm.free()
    o.matrix_world = Matrix.Translation(c) @ out.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((0.302, 0.302, 0.285, 1))
    o.data.materials.append(_mat("ball", (0.070, 0.115, 0.172), 0, 0.36, 0.25))
    for p in o.data.polygons:
        p.use_smooth = True
    for t in (28, 42, 56, 70):
        a = math.radians(t)
        torus(c + out * 0.285 * math.cos(a), 0.302 * math.sin(a), 0.0022, _mat("ring", (0.047, 0.080, 0.122), 0, 0.4), out)
    torus(c, 0.308, 0.017, RUBBER(), out)
    cyl(c - out * 0.055, c, 0.315, f, 0.014, 72)
    box(c - out * 0.10 - up * 0.085, (0.53, 0.045, 0.38), f, 0.014, rot(x=-18))
    sides(lambda s: box((s * 0.272, 0.085, 1.02), (0.025, 0.13, 0.17), f, 0.01, rot(x=-12)))


@model("hyper", az=-38, el=27)
def back_bench():
    """Life Fitness back extension bench (127 × 94 cm) as it stands in the gym: grey saddle pads, calf rollers, studded foot plates"""
    f, g, cap = DARK(), GREYV(), _mat("cap", (0.10, 0.10, 0.10), 0, 0.5)
    # base: bow in front, spine, cross foot behind
    tube([(-0.455, -0.595, 0.048), (-0.27, -0.45, 0.048), (0.27, -0.45, 0.048), (0.455, -0.595, 0.048)], 0.046, f, 0.20)
    bent([(0, -0.44, 0.058), (0, 0.56, 0.058)], 0.09, 0.095, f, 0, 0.038)
    tube([(-0.345, 0.575, 0.048), (0.345, 0.575, 0.048)], 0.046, f, 0)
    e = V((0.185, -0.145, 0)).normalized()
    sides(lambda s: cyl((s * 0.455, -0.595, 0.048), (s * (0.455 + e.x * 0.014), -0.595 + e.y * 0.014, 0.048), 0.044, cap, 0.005))
    sides(lambda s: cyl((s * 0.345, 0.575, 0.048), (s * 0.359, 0.575, 0.048), 0.044, cap, 0.005))
    # two leaning links carry the pads: a strut in a sleeve and a post on a hinge
    bent([(0, -0.175, 0.08), (0, -0.055, 0.38)], 0.062, 0.085, f, 0, 0.026)
    bent([(0, -0.06, 0.37), (0, 0.055, 0.66)], 0.046, 0.064, f, 0, 0.02)
    box((0, 0.13, 0.12), (0.115, 0.16, 0.10), f, 0.016)
    bent([(0, 0.10, 0.12), (0, 0.27, 0.56)], 0.064, 0.08, f, 0, 0.026)
    sides(lambda s: cyl((s * 0.057, 0.13, 0.13), (s * 0.066, 0.13, 0.13), 0.013, CHROME(), 0.003))
    bent([(0, -0.10, 0.80), (0, 0.33, 0.54)], 0.062, 0.05, f, 0, 0.022)
    bent([(0, -0.112, 0.807), (0, -0.10, 0.80)], 0.058, 0.046, STEEL(), 0, 0.02)
    # toothed plate the strut locks into
    teeth = [(-0.085, 0.53), (-0.06, 0.73), (0.05, 0.70), (0.125, 0.60), (0.125, 0.515)]
    for i in range(4):
        y = 0.095 - i * 0.045
        teeth += [(y, 0.52), (y - 0.008, 0.565), (y - 0.024, 0.565), (y - 0.024, 0.522)]
    slab(teeth, -0.052, 0.008, f, 0, 0.002)
    # saddle pads: the hips bend over the edge, the thighs lie on the slope behind it
    prof = [(-0.105, 0.625), (-0.115, 0.845), (-0.052, 0.915), (0.14, 0.75), (0.09, 0.67), (0.004, 0.782), (-0.024, 0.778), (-0.030, 0.625)]
    sides(lambda s: slab(prof, s * 0.19, 0.268, g, 0.045, 0.034, _mat("seam", (0.13, 0.128, 0.122), 0, 0.6)))
    # one tube under both pads, its ends are the handles
    tube([(-0.415, -0.25, 0.815), (-0.365, -0.03, 0.80), (-0.30, 0.022, 0.745), (0.30, 0.022, 0.745), (0.365, -0.03, 0.80), (0.415, -0.25, 0.815)], 0.0155, f, 0.05)
    for s in (-1, 1):
        a, b = V((s * 0.379, -0.09, 0.804)), V((s * 0.415, -0.25, 0.815))
        cyl(a, b, 0.0205, RUBBER(), 0.004)
        cyl(a - (b - a).normalized() * 0.012, a, 0.0225, WHITE(), 0.003)
    # calf rollers on a curved arm
    box((0, 0.375, 0.088), (0.12, 0.15, 0.06), f, 0.022)
    bent([(0, 0.345, 0.08), (0, 0.51, 0.19), (0, 0.63, 0.35), (0, 0.585, 0.53)], 0.056, 0.056, f, 0.13, 0.022)
    cyl((-0.33, 0.585, 0.495), (0.33, 0.585, 0.495), 0.016, STEEL(), 0)
    for s in (-1, 1):
        cyl((s * 0.075, 0.585, 0.495), (s * 0.35, 0.585, 0.495), 0.066, g, 0.014, 56)
        cyl((s * 0.35, 0.585, 0.495), (s * 0.358, 0.585, 0.495), 0.050, cap, 0.004)
        cyl((s * 0.358, 0.585, 0.495), (s * 0.362, 0.585, 0.495), 0.030, f, 0.002)
        studs((s * 0.228, 0.545, 0.205), (0.158, 0.335, 0.028), rot(x=51), 5, 10)
    cyl((-0.20, 0.525, 0.19), (0.20, 0.525, 0.19), 0.020, STEEL(), 0)


def rack_frame(w=0.56, y0=-0.34, y1=0.62, h=2.30, f=None):
    f = f or FRAMEH()
    for s in (-1, 1):
        for y in (y0, y1):
            beam([(s * w, y, 0.05), (s * w, y, h)], 0.075, 0.075, f, 0)
            holes(s * w, y, 0.35, h - 0.2)
        beam([(s * w, y0 - 0.30, 0.05), (s * w, y1, 0.05)], 0.075, 0.075, f, 0)
        beam([(s * w, y0, h), (s * w, y1, h)], 0.075, 0.075, f, 0)
        foot((s * w, y0 - 0.28)); foot((s * w, y1))
    for y in (y0, y1):
        beam([(-w, y, h), (w, y, h)], 0.075, 0.075, f, 0)
    beam([(-w, y1, 0.30), (w, y1, 0.30)], 0.075, 0.075, f, 0)


@model("rack")
def rack():
    """power rack: four uprights, loaded bar in the hooks, spotter arms, chin-up bar, plates parked at the back"""
    rack_frame()
    for s in (-1, 1):
        box((s * 0.56, -0.42, 1.36), (0.07, 0.10, 0.03), STEEL(), 0.006)
        box((s * 0.56, -0.47, 1.40), (0.07, 0.02, 0.10), STEEL(), 0.006)
        beam([(s * 0.56, -0.36, 0.72), (s * 0.56, 0.62, 0.72)], 0.05, 0.07, STEEL(), 0)
        for z, r in ((0.52, 0.225), (1.10, 0.20)):
            horn((s * 0.60, 0.62, z), (s, 0, 0), 2, r, 0.22)
    tube([(-0.56, -0.34, 2.22), (-0.30, -0.44, 2.22), (0.30, -0.44, 2.22), (0.56, -0.34, 2.22)], 0.017, CHROME(), 0.06)
    olybar((0, -0.42, 1.41), 1.06, sizes=[0.225, 0.225], sleeve=0.32)
    box((0, 0.14, 0.012), (1.04, 0.90, 0.024), RUBBER(), 0.006)


def smith_hs(lean):
    """Hammer Strength Smith machine, 127 × 220 × 237 cm: front uprights with the hook plates, chrome rods right behind
    them, counterweights in the dark columns at the back. lean = angle of the bar's path (HSSM 7°, HSSMV 0°)"""
    f, w, top = FRAME(), 0.66, 2.26
    k = math.tan(math.radians(lean))
    front = lambda z: -0.46 + (z - 0.09) * k if lean else -0.30      # y of the upright at height z
    rod = lambda z: front(z) + 0.155
    n = V((0, k, 1)).normalized()                                    # along the upright
    b = V((0, 1, -k)).normalized()                                   # towards the back, square to it
    bar_z = 1.13

    def side(s):
        x = s * w
        beam([(x, -0.62, 0.05), (x, 0.62, 0.05)], 0.10, 0.075, f, 0)
        for y in (-0.60, 0.60):
            foot((x, y)); cyl((x, y * 0.95, 0.085), (x, y * 0.95, 0.094), 0.012, DARK(), 0.002)
        beam([(x, front(0.09), 0.09), (x, front(top), top)], 0.075, 0.115, f, 0)
        # dark cover of the counterweight, bent tube from its top to the upright
        box((x, 0.43, 1.03), (0.17, 0.25, 1.88), DARK(), 0.012)
        beam([(x, 0.47, 1.40), (x, 0.47, top - 0.045), (x, front(top) + 0.03, top - 0.045)], 0.07, 0.07, f, 0.16).data.twist_mode = "MINIMUM"
        for y in (0.33, rod(top) - 0.05):                            # pulleys of the counterweight cable
            box((x, y, top - 0.10), (0.012, 0.09, 0.13), STEEL(), 0.004)
            cyl((x - 0.018, y, top - 0.12), (x + 0.018, y, top - 0.12), 0.042, DARK(), 0.004)
        box((x, front(top) + 0.05, top + 0.035), (0.05, 0.07, 0.06), STEEL(), 0.008)
        # rod with its sockets
        cyl((x, rod(0.13), 0.13), (x, rod(top - 0.06), top - 0.06), 0.0155, CHROME(), 0.002)
        for z, h in ((0.10, 0.07), (top - 0.20, 0.10)):
            cyl((x, rod(z), z), (x, rod(z + h), z + h), 0.028, STEEL(), 0.004)
        cyl((x, rod(top - 0.24), top - 0.24), (x, rod(top - 0.20), top - 0.20), 0.032, RUBBER(), 0.006)
        # plate with eleven hooks on the inner side of the upright
        prof, u = [(0.24, 0.0)], 0.27
        prof.append((0.24, 0.115))
        for _ in range(11):
            prof += [(u + 0.050, 0.125), (u + 0.036, 0.122), (u + 0.026, 0.096), (u + 0.026, 0.080), (u + 0.036, 0.066), (u + 0.052, 0.062), (u + 0.070, 0.070), (u + 0.095, 0.092), (u + 0.130, 0.104)]
            u += 0.163
        prof += [(u + 0.03, 0.115), (u + 0.03, 0.0)]
        o = V((s * (w - 0.043), front(0.09), 0.09))
        pts = [o + n * a + b * c + V((d, 0, 0)) for d in (-0.005, 0.005) for a, c in prof]
        m = len(prof)
        me = bpy.data.meshes.new("hooks")
        tri = tessellate_polygon([[V((a, c, 0)) for a, c in prof]])
        me.from_pydata(pts, [], [t[::-1] for t in tri] + [tuple(m + i for i in t) for t in tri] + [(i, m + i, m + (i + 1) % m, (i + 1) % m) for i in range(m)])
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        kit._add(me, STEEL())
        # safety stop low on the rod
        c = V((x, rod(0.40), 0.40))
        cyl(c - n * 0.05, c + n * 0.05, 0.036, DARK(), 0.006)
        box(c + b * -0.05 + V((-s * 0.02, 0, 0)), (0.05, 0.12, 0.05), DARK(), 0.012, rot(x=-lean))
        cyl(c + V((s * 0.03, 0, 0)), c + V((s * 0.11, 0, 0)), 0.013, RUBBER(), 0.004)
        # carriage of the bar with its hook
        c = V((x, rod(bar_z), bar_z))
        cyl(c - n * 0.085, c + n * 0.085, 0.036, DARK(), 0.006)
        cyl(c + V((-s * 0.075, 0, 0)), c + V((s * 0.075, 0, 0)), 0.036, DARK(), 0.006)
        box(c + b * -0.05 + n * 0.02 + V((-s * 0.055, 0, 0)), (0.022, 0.09, 0.05), DARK(), 0.008, rot(x=-lean))
        # plate horns on the outside of the column
        for z in (0.42, 0.87, 1.32, 1.77):
            box((s * (w + 0.088), 0.47, z), (0.012, 0.07, 0.13), STEEL(), 0.004)
            a = V((s * (w + 0.09), 0.47, z))
            cyl(a, a + V((s * 0.03, 0, 0.002)), 0.034, DARK(), 0.004)
            cyl(a, a + V((s * 0.19, 0, 0.018)), 0.023, DARK(), 0.005)
            cyl(a + V((s * 0.19, 0, 0.018)), a + V((s * 0.194, 0, 0.0184)), 0.024, STEEL(), 0.001)
    sides(side)
    # ties: top front, back with the name plate and two braces
    beam([(-w, front(top) + 0.02, top - 0.045), (w, front(top) + 0.02, top - 0.045)], 0.05, 0.075, f, 0)
    beam([(-w, 0.47, 1.80), (w, 0.47, 1.80)], 0.05, 0.09, f, 0)
    sides(lambda s: beam([(s * 0.24, 0.47, 1.77), (s * (w - 0.08), 0.47, 1.40)], 0.045, 0.06, f, 0))
    box((0, 0.443, 1.80), (0.20, 0.006, 0.075), DARK(), 0.003)
    # the bar: black grip, long chrome sleeves
    y = rod(bar_z)
    cyl((-w, y, bar_z), (w, y, bar_z), 0.0150, DARK(), 0.002)
    for s in (-1, 1):
        cyl((s * (w + 0.075), y, bar_z), (s * 1.10, y, bar_z), 0.025, CHROME(), 0.004)


@model("smith", az=-52, el=17)
def smith():
    smith_hs(7)


@model("smith-v", az=-52, el=17)
def smith_v():
    smith_hs(0)


@model("platform")
def platform():
    """lifting platform: oak in the middle, rubber where the plates land, a loaded bar"""
    box((0, 0, 0.025), (0.96, 1.18, 0.05), WOOD(), 0.004)
    for i in range(5):
        box((-0.384 + i * 0.192, 0, 0.0505), (0.003, 1.17, 0.002), DARK(), 0.0005)
    sides(lambda s: box((s * 0.77, 0, 0.025), (0.57, 1.18, 0.05), RUBBER(), 0.004))
    f = FRAMEH()
    for y in (-0.61, 0.61):
        beam([(-1.08, y, 0.03), (1.08, y, 0.03)], 0.04, 0.06, f, 0)
    sides(lambda s: beam([(s * 1.08, -0.61, 0.03), (s * 1.08, 0.61, 0.03)], 0.04, 0.06, f, 0))
    olybar((0, 0, 0.275), 1.04, sizes=[0.225, 0.225, 0.225], sleeve=0.36)


def dumbbell(c, axis=(1, 0, 0), r=0.075, l=0.10, handle=0.13, z=None):
    """round rubber dumbbell with a knurled steel handle"""
    c, d = V(c), V(axis).normalized()
    cyl(c - d * handle / 2, c + d * handle / 2, 0.0165, CHROME(), 0.002)
    for s in (-1, 1):
        a = c + d * s * handle / 2
        cyl(a, a + d * s * l, r, IRON(), 0.012, 48)
        cyl(a + d * s * l, a + d * s * (l + 0.002), r * 0.62, STEEL(), 0.001)
        cyl(a - d * s * 0.004, a + d * s * 0.012, r * 0.5, STEEL(), 0.003)


def db_rack(x0, x1, y=0, n=12, tiers=((0.46, -0.15), (0.86, 0.10)), big=0.095, small=0.055):
    """a straight rack with rows of dumbbells, handles pointing at the person"""
    f = FRAMEH()
    for x in (x0 + 0.05, (x0 + x1) / 2, x1 - 0.05):
        beam([(x, y - 0.26, 0.05), (x, y + 0.26, 0.05)], 0.07, 0.07, f, 0)
        beam([(x, y + 0.02, 0.05), (x, y + 0.24, 1.02)], 0.07, 0.07, f, 0)
        foot((x, y - 0.24)); foot((x, y + 0.24))
    for k, (z, dy) in enumerate(tiers):
        for q in (-0.09, 0.09):
            beam([(x0, y + dy + q, z + q * 0.28), (x1, y + dy + q, z + q * 0.28)], 0.045, 0.03, f, 0)
        for i in range(n):
            t = i / max(1, n - 1)
            r = small + (big - small) * (t if k == 0 else t * 0.6)
            x = x0 + 0.10 + (x1 - x0 - 0.2) * t
            dumbbell((x, y + dy, z + r * 0.95 + 0.01), (0, 1, 0.28), r, 0.09, 0.12)


@model("dbrack", ppm=150)
def dbrack():
    """the L of this gym: a long rack along the wall and a short one around the corner"""
    k = 1 / 27
    x0, x1, yl = (657 - 733.5) * k, (824 - 733.5) * k, -(302 - 289) * k
    db_rack(x0, x1, yl, 24)
    M = Matrix.Translation(V(((650 - 733.5) * k, 0, 0))) @ rot(z=90)
    old = set(bpy.data.objects)
    db_rack(-0.92, 0.92, 0, 8)
    for o in set(bpy.data.objects) - old:
        o.matrix_world = M @ o.matrix_world


def _dbrack_side():
    db_rack(-0.95, 0.95, 0, 9)


PORTRAIT["dbrack"] = _dbrack_side


# ================= cables, chin-up, functional =================
@model("cable", ppm=170)
def cable():
    """cable crossover along the wall: two stack towers, a top beam with grips, a pulley and handle on each"""
    f = FRAME()
    for s in (-1, 1):
        tower((0, s * 1.52), 0.56, 0.26, 1.62, face=-s)
        beam([(0, s * 1.34, 0.05), (0, s * 1.34, 2.26)], 0.10, 0.10, f, 0)
        for i in range(18):
            cyl((0.051, s * 1.34, 0.4 + i * 0.09), (0.053, s * 1.34, 0.4 + i * 0.09), 0.013, DARK(), 0, 16)
            cyl((-0.053, s * 1.34, 0.4 + i * 0.09), (-0.051, s * 1.34, 0.4 + i * 0.09), 0.013, DARK(), 0, 16)
        z = 1.72 if s > 0 else 0.62
        box((0, s * 1.34, z), (0.15, 0.15, 0.20), DARK(), 0.02)
        box((0, s * 1.18, z), (0.05, 0.18, 0.09), STEEL(), 0.012)
        cyl((-0.02, s * 1.10, z), (0.02, s * 1.10, z), 0.055, DARK())
        cyl((0, s * 1.06, z - 0.02), (0, s * 0.92, z - 0.22), 0.005, STEEL(), 0)
        p = V((0, s * 0.92, z - 0.22))
        tube([p, p + V((0.07, -s * 0.03, -0.10)), p + V((0.07, -s * 0.03, -0.12))], 0.007, CHROME(), 0.02)
        tube([p, p + V((-0.07, -s * 0.03, -0.10)), p + V((-0.07, -s * 0.03, -0.12))], 0.007, CHROME(), 0.02)
        grip(p + V((-0.07, -s * 0.03, -0.12)), p + V((0.07, -s * 0.03, -0.12)), 0.017)
        beam([(-0.36, s * 1.34, 0.05), (0.36, s * 1.34, 0.05)], 0.09, 0.08, f, 0)
        foot((-0.34, s * 1.34)); foot((0.34, s * 1.34))
    beam([(0, -1.36, 2.26), (0, 1.36, 2.26)], 0.10, 0.10, f, 0)
    for s in (-1, 1):
        tube([(0, s * 0.62, 2.24), (0.26, s * 0.62, 2.20), (0.26, s * 0.24, 2.20), (0, s * 0.24, 2.24)], 0.017, CHROME(), 0.05)
        tube([(0, s * 0.62, 2.24), (-0.26, s * 0.62, 2.20), (-0.26, s * 0.24, 2.20), (0, s * 0.24, 2.24)], 0.017, CHROME(), 0.05)


OPTS["cable"]["az"] = 52


def dimple(c, s, r=None):
    """rubber foot plate with round studs, as on the cable tower of this gym"""
    M = Matrix.Translation(V(c)) @ (r or Matrix())
    box(c, s, RUBBER(), 0.03, r)
    nx, nz = max(2, int(s[0] / 0.05)), max(2, int(s[2] / 0.05))
    for i in range(nx):
        for j in range(nz):
            p = V((-s[0] / 2 + (i + 0.5) * s[0] / nx, -s[1] / 2, -s[2] / 2 + (j + 0.5) * s[2] / nz))
            cyl(M @ p, M @ (p + V((0, -0.008, 0))), 0.016, DARK(), 0.004, 16)


from kit import _mat
SHROUD = lambda: _mat("shroud", (0.50, 0.505, 0.52), 0.1, 0.35, 0.3)


def cable_tower(y, h=1.92, w=0.70, d=0.24):
    """two light covers side by side, a bent tube around each, rods, the stack and the cable in the gap (photo)"""
    f = FRAME()
    for s in (-1, 1):
        box((s * 0.18, y, h / 2 + 0.06), (0.27, d - 0.03, h - 0.24), SHROUD(), 0.05)
        tube([(s * w / 2, y, 0.03), (s * w / 2, y, h), (s * 0.05, y, h + 0.02), (s * 0.05, y, h - 0.3)], 0.045, DARK(), 0.16)
        cyl((s * w / 2, y, 0), (s * w / 2, y, 0.035), 0.075, RUBBER(), 0.01)
        cyl((s * 0.022, y - 0.02, 0.2), (s * 0.022, y - 0.02, h - 0.05), 0.009, CHROME(), 0.001)
    beam([(-w / 2, y, 0.16), (w / 2, y, 0.16)], 0.06, 0.07, f, 0)
    for i in range(14):
        box((0, y - 0.03, 0.24 + i * 0.036), (0.075, d - 0.06, 0.030), IRON(), 0.003)


@model("cab-lat", az=-42)
def cable_lat():
    """lat station on the cable tower: overhead arm with a long bar, long seat, two thick thigh rollers"""
    f = FRAME()
    y = 0.42
    cable_tower(y)
    beam([(0, y, 1.80), (0, y, 2.16), (0, -0.10, 2.20)], 0.09, 0.09, f, 0.12)
    cyl((-0.022, -0.10, 2.12), (0.022, -0.10, 2.12), 0.065, DARK())
    cyl((0, -0.15, 2.10), (0, -0.16, 1.86), 0.005, STEEL(), 0)
    tube([(-0.54, -0.20, 1.70), (-0.38, -0.16, 1.84), (0.38, -0.16, 1.84), (0.54, -0.20, 1.70)], 0.016, CHROME(), 0.05)
    sides(lambda s: grip((s * 0.42, -0.171, 1.805), (s * 0.54, -0.20, 1.70), 0.021))
    beam([(0, y - 0.10, 0.40), (0, -0.34, 0.40), (0, -0.44, 0.05)], 0.09, 0.08, f, 0.10)
    foot((0, -0.43), 0.16, 0.12)
    pad((0, -0.30, 0.50), (0.36, 0.42, 0.10))
    beam([(0, y - 0.10, 0.78), (0, 0.04, 0.78)], 0.08, 0.08, f, 0)
    beam([(0, 0.04, 0.40), (0, 0.04, 0.78)], 0.07, 0.07, f, 0)
    cyl((-0.34, 0.02, 0.72), (0.34, 0.02, 0.72), 0.02, CHROME())
    sides(lambda s: roller((s * 0.20, 0.02, 0.72), 0.27, 0.085))


@model("cab-row", az=-40)
def cable_row():
    """low row on the cable tower: long bench on a bent beam, studded foot plates, close grip on the cable"""
    f = FRAME()
    y = 0.78
    cable_tower(y)
    beam([(0, y - 0.10, 0.66), (0, 0.46, 0.62), (0, 0.34, 0.34), (0, -0.84, 0.34)], 0.11, 0.09, f, 0.16)
    beam([(0, -0.80, 0.34), (0, -0.84, 0.04)], 0.09, 0.08, f, 0)
    foot((0, -0.84), 0.20, 0.12)
    pad((0, -0.52, 0.44), (0.34, 0.76, 0.10))
    for s in (-1, 1):
        beam([(0, 0.26, 0.34), (s * 0.27, 0.26, 0.34)], 0.06, 0.06, f, 0)
        dimple((s * 0.24, 0.26, 0.40), (0.18, 0.035, 0.38), rot(x=-34))
        tube([(s * 0.05, y - 0.16, 0.80), (s * 0.24, y - 0.20, 0.80), (s * 0.32, y - 0.06, 0.80)], 0.024, f, 0.08)
    box((0, y - 0.15, 0.84), (0.10, 0.10, 0.26), DARK(), 0.025)
    cyl((-0.025, y - 0.22, 0.86), (0.025, y - 0.22, 0.86), 0.085, DARK())
    cyl((-0.028, y - 0.22, 0.86), (0.028, y - 0.22, 0.86), 0.03, CHROME())
    a, b = V((0, y - 0.25, 0.78)), V((0, 0.10, 0.70))
    cyl(a, b, 0.006, STEEL(), 0)
    for s in (-1, 1):
        tube([b, b + V((s * 0.07, -0.09, 0)), b + V((s * 0.07, -0.13, 0))], 0.010, CHROME(), 0.02)
        grip(b + V((s * 0.07, -0.13, -0.06)), b + V((s * 0.07, -0.13, 0.06)), 0.019)


@model("chin")
def gravitron():
    """assisted chin/dip (Taurus): stack, steps, knee pad on a lever, dip bars, chin-up grips on top"""
    f = FRAME()
    tower((0, 0.56), 0.62, 0.26, 1.60)
    for s in (-1, 1):
        beam([(s * 0.42, 0.62, 0.05), (s * 0.42, -0.66, 0.05)], 0.09, 0.08, f, 0)
        beam([(s * 0.42, 0.44, 0.05), (s * 0.42, 0.40, 2.22), (s * 0.40, -0.10, 2.30)], 0.09, 0.09, f, 0.12)
        beam([(s * 0.42, 0.40, 1.16), (s * 0.36, 0.10, 1.16)], 0.06, 0.06, f, 0)
        grip((s * 0.34, 0.12, 1.17), (s * 0.30, -0.30, 1.17), 0.024)
        foot((s * 0.42, -0.62)); foot((s * 0.42, 0.60))
        grip((s * 0.40, -0.10, 2.29), (s * 0.58, -0.20, 2.20), 0.021)
        tube([(s * 0.16, 0.0, 2.28), (s * 0.16, -0.24, 2.28)], 0.017, CHROME(), 0)
        grip((s * 0.16, -0.10, 2.28), (s * 0.16, -0.26, 2.28), 0.021)
        for z, y in ((0.26, -0.60), (0.50, -0.46)):
            pass
    beam([(-0.40, 0.40, 2.22), (0.40, 0.40, 2.22)], 0.09, 0.09, f, 0)
    beam([(-0.40, -0.02, 2.28), (0.40, -0.02, 2.28)], 0.06, 0.06, f, 0)
    for z, y in ((0.20, -0.62), (0.42, -0.50)):
        tread((0, y, z), (0.80, 0.18, 0.03))
        sides(lambda s: beam([(s * 0.40, y, 0.05), (s * 0.40, y, z)], 0.05, 0.05, f, 0))
    pad((0, -0.10, 0.72), (0.46, 0.30, 0.10))
    beam([(0, 0.36, 0.60), (0, -0.10, 0.64)], 0.07, 0.07, f, 0)
    pivot((0, 0.38, 0.60), w=0.2, r=0.06)


def kettlebell(c, r=0.10, mat=None):
    c = V(c)
    ball(c + V((0, 0, r * 0.95)), r, mat or IRON(), (1, 1, 0.95))
    cyl(c, c + V((0, 0, 0.03)), r * 0.62, mat or IRON(), 0.01)
    k = r / 0.10
    tube([c + V((-0.055 * k, 0, 0.15 * k)), c + V((-0.066 * k, 0, 0.245 * k)), c + V((0.066 * k, 0, 0.245 * k)), c + V((0.055 * k, 0, 0.15 * k))], 0.0155 * k, STEEL(), 0.04 * k)


def bag_body(c, h=1.10, r=0.17):
    x, y, z = c
    cyl((x, y, z), (x, y, z + h), r, CANVAS(), 0.05, 64)
    for t in (0.10, 0.5, 0.90):
        torus((x, y, z + h * t), r + 0.0005, 0.007, _strap(), (0, 0, 1))
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        cyl((x + math.cos(a) * r * 0.86, y + math.sin(a) * r * 0.86, z + h - 0.01), (x, y, z + h + 0.30), 0.009, CHROME(), 0)
    cyl((x, y, z + h + 0.28), (x, y, z + h + 0.40), 0.018, STEEL())


from kit import _mat
_strap = lambda: _mat("strap", (0.32, 0.32, 0.315), 0, 0.5)


@model("rig", ppm=170)
def rig():
    """SYNRGY360: monkey bars between two arches, a bag, straps, kettlebells, a step and a ball rack"""
    f = FRAME()
    for x in (-1.36, 0.0, 1.36):
        for s in (-1, 1):
            beam([(x, s * 0.66, 0.05), (x, s * 0.60, 2.34)], 0.10, 0.10, f, 0)
            foot((x, s * 0.66), 0.2, 0.2)
        beam([(x, -0.62, 2.36), (x, 0.62, 2.36)], 0.10, 0.10, f, 0)
    for s in (-1, 1):
        beam([(-1.40, s * 0.60, 2.36), (1.40, s * 0.60, 2.36)], 0.10, 0.10, f, 0)
    for i in range(5):
        cyl((-1.12 + i * 0.22, -0.58, 2.36), (-1.12 + i * 0.22, 0.58, 2.36), 0.019, CHROME())
    beam([(0.68, -0.60, 2.36), (0.68, 0.60, 2.36)], 0.08, 0.08, f, 0)
    bag_body((0.68, 0.0, 0.62), 1.15, 0.18)
    # shelves with balls and bells on one end
    for z in (0.32, 0.80, 1.24):
        box((-1.36, 0, z), (0.34, 1.12, 0.025), DARK(), 0.008)
    for i, y in enumerate((-0.40, -0.13, 0.14, 0.41)):
        ball((-1.36, y, 1.24 + 0.135), 0.12, RUBBER())
        kettlebell((-1.36, y, 0.815), 0.075 + 0.008 * i)
        kettlebell((-1.36, y, 0.335), 0.10)
    # straps
    for s in (-1, 1):
        tube([(-0.35, 0.40 * s, 2.34), (-0.35 + 0.02, 0.36 * s, 1.30)], 0.008, _strap(), 0)
        tube([(-0.33, 0.36 * s, 1.30), (-0.40, 0.36 * s, 1.14), (-0.26, 0.36 * s, 1.14), (-0.33, 0.36 * s, 1.30)], 0.007, _strap(), 0)
        grip((-0.40, 0.36 * s, 1.14), (-0.26, 0.36 * s, 1.14), 0.017)
    box((0.68, -0.46, 0.20), (0.62, 0.32, 0.40), DARK(), 0.03)
    box((0.68, -0.46, 0.405), (0.60, 0.30, 0.02), RUBBER(), 0.008)


def sled_body(x=0):
    f = DARK()
    for s in (-1, 1):
        beam([(x - 0.52, s * 0.26, 0.05), (x + 0.44, s * 0.26, 0.05), (x + 0.56, s * 0.26, 0.16)], 0.09, 0.05, f, 0.1)
        beam([(x - 0.40, s * 0.26, 0.05), (x - 0.40, s * 0.26, 1.02)], 0.05, 0.05, f, 0)
        grip((x - 0.40, s * 0.26, 0.62), (x - 0.40, s * 0.26, 1.02), 0.034)
    beam([(x + 0.30, -0.26, 0.10), (x + 0.30, 0.26, 0.10)], 0.07, 0.05, f, 0)
    beam([(x - 0.40, -0.26, 0.10), (x - 0.40, 0.26, 0.10)], 0.07, 0.05, f, 0)
    beam([(x - 0.40, 0, 0.10), (x + 0.30, 0, 0.10)], 0.20, 0.03, f, 0)
    cyl((x + 0.02, 0, 0.10), (x + 0.02, 0, 0.52), 0.025, CHROME())
    for i in range(3):
        plate((x + 0.02, 0, 0.145 + i * 0.052), (0, 0, 1), 0.225, 0.048)


def turf_lane(l, w):
    box((0, 0, 0.012), (l, w, 0.024), TURF(), 0.006)
    for s in (-1, 1):
        box((0, s * (w / 2 - 0.05), 0.0125), (l - 0.02, 0.035, 0.026), WHITE(), 0.002)


@model("turf", ppm=130)
def turf():
    """artificial turf with a loaded sled on it"""
    turf_lane(6.66, 1.04)
    for i in range(1, 7):
        box((-3.33 + i * 0.95, 0, 0.0125), (0.03, 0.92 if i in (1, 6) else 0.30, 0.026), WHITE(), 0.002)
    sled_body(-1.9)


def _sled_side():
    sled_body()


PORTRAIT["turf"] = _sled_side
OPTS["turf"]["az"] = -60


@model("bag")
def bag():
    """heavy bag on its chains"""
    bag_body((0, 0, 0.45), 1.20, 0.19)
    cyl((0, 0, 2.00), (0, 0, 2.03), 0.055, STEEL(), 0.008)


# ================= cardio: dark graphite housings, a screen each; the console is at the −x end on the map =================
def console(c, w=0.46, h=0.30, tilt=28):
    R = rot(x=-tilt)
    box(c, (w, 0.05, h), DARK(), 0.022, R)
    p = V(c) + R @ V((0, -0.027, 0.0))
    box(p, (w * 0.80, 0.004, h * 0.70), SCREEN(), 0.004, R)
    for i, k in enumerate((0.10, 0.16, 0.13, 0.20, 0.17, 0.24)):
        q = V(c) + R @ V((-0.10 * w / 0.46 + i * 0.04 * w / 0.46, -0.031, -0.06 + k * 0.18))
        box(q, (0.022, 0.003, k * 0.36), WHITE(), 0.001, R)


GRAPH = lambda: _mat("graph", (0.115, 0.117, 0.12), 0.25, 0.40, 0.2)


@model("tread", turn=90, az=-36)
def treadmill():
    """treadmill: belt between two rails, rounded hood, uprights with the console"""
    g = GRAPH()
    box((0, -0.05, 0.13), (0.80, 1.86, 0.14), DARK(), 0.04)
    box((0, -0.14, 0.206), (0.52, 1.66, 0.010), RUBBER(), 0.004)
    sides(lambda s: box((s * 0.335, -0.14, 0.215), (0.13, 1.68, 0.03), g, 0.012))
    sides(lambda s: box((s * 0.335, -0.14, 0.232), (0.07, 1.50, 0.006), _strap(), 0.002))
    box((0, 0.80, 0.24), (0.84, 0.40, 0.22), g, 0.08)
    cyl((-0.30, -0.985, 0.15), (0.30, -0.985, 0.15), 0.05, STEEL())
    for s in (-1, 1):
        beam([(s * 0.42, 0.78, 0.10), (s * 0.42, 0.62, 1.22), (s * 0.40, 0.10, 1.06)], 0.06, 0.10, FRAME(), 0.18)
        grip((s * 0.40, 0.36, 1.155), (s * 0.40, 0.10, 1.075), 0.026)
    box((0, 0.60, 1.18), (0.86, 0.20, 0.08), g, 0.035)
    console((0, 0.66, 1.42), 0.62, 0.40, 14)
    grip((-0.16, 0.44, 1.18), (0.16, 0.44, 1.18), 0.022)


@model("ellip", turn=90, az=-52)
def elliptical():
    """cross trainer: flywheel housing in front, two foot platforms on long arms, moving handlebars"""
    g = GRAPH()
    cyl((-0.16, 0.56, 0.46), (0.16, 0.56, 0.46), 0.40, g, 0.05, 72)
    cyl((-0.166, 0.56, 0.46), (0.166, 0.56, 0.46), 0.15, STEEL(), 0.01)
    beam([(0, -0.95, 0.05), (0, 0.98, 0.05)], 0.12, 0.08, FRAME(), 0)
    for y in (-0.94, 0.94):
        beam([(-0.30, y, 0.05), (0.30, y, 0.05)], 0.09, 0.08, FRAME(), 0)
        sides(lambda s: foot((s * 0.29, y)))
    for s in (-1, 1):
        o = 0.10 * s
        beam([(s * 0.21, 0.52, 0.40 + o), (s * 0.21, -0.92, 0.16)], 0.05, 0.07, FRAME(), 0)
        tread((s * 0.21, -0.28 + o, 0.33 + o * 0.6), (0.17, 0.42, 0.035), rot(x=9))
        box((s * 0.21, -0.07 + o, 0.40 + o * 0.6), (0.17, 0.04, 0.08), g, 0.015)
        cyl((s * 0.21, -0.92, 0.12), (s * 0.25, -0.92, 0.12), 0.06, RUBBER())
        beam([(s * 0.25, 0.44 - o, 0.36), (s * 0.27, 0.36, 1.06), (s * 0.27, 0.10 + o * 1.4, 1.46)], 0.045, 0.045, FRAME(), 0.12)
        grip((s * 0.27, 0.20 + o * 0.9, 1.32), (s * 0.27, 0.09 + o * 1.5, 1.50), 0.023)
        tube([(s * 0.03, 0.40, 1.10), (s * 0.17, 0.26, 1.12), (s * 0.15, 0.14, 1.20)], 0.017, RUBBER(), 0.05)
    beam([(0, 0.62, 0.70), (0, 0.44, 1.30)], 0.10, 0.12, g, 0)
    console((0, 0.46, 1.44), 0.46, 0.32, 18)


@model("stair", az=-36)
def stairclimber():
    """stair climber: revolving steps between two side covers, long rails, console on top"""
    g = GRAPH()
    f = FRAME()
    for s in (-1, 1):
        box((s * 0.36, 0.05, 0.42), (0.09, 1.02, 0.84), g, 0.04)
        beam([(s * 0.36, 0.44, 0.70), (s * 0.36, 0.40, 1.58), (s * 0.34, -0.40, 1.26), (s * 0.34, -0.44, 0.80)], 0.05, 0.05, f, 0.12)
        grip((s * 0.35, 0.14, 1.475), (s * 0.342, -0.28, 1.31), 0.03)
    for i in range(4):
        y, z = -0.42 + i * 0.22, 0.20 + i * 0.19
        box((0, y, z), (0.62, 0.25, 0.035), RUBBER(), 0.008)
        for k in range(4):
            box((0, y - 0.08 + k * 0.05, z + 0.0185), (0.56, 0.008, 0.005), _strap(), 0.001)
        box((0, y - 0.115, z - 0.09), (0.62, 0.02, 0.17), g, 0.006)
    box((0, 0.42, 0.44), (0.66, 0.24, 0.88), g, 0.05)
    beam([(-0.34, 0.42, 1.50), (0.34, 0.42, 1.50)], 0.08, 0.08, f, 0)
    console((0, 0.42, 1.74), 0.56, 0.36, 12)


@model("bike", turn=90, az=-56)
def upright_bike():
    """upright bike: round flywheel cover, saddle on a post, handlebar and console"""
    g = GRAPH()
    f = FRAME()
    cyl((-0.10, 0.20, 0.40), (0.10, 0.20, 0.40), 0.30, g, 0.05, 72)
    cyl((-0.106, 0.20, 0.40), (0.106, 0.20, 0.40), 0.11, STEEL(), 0.01)
    beam([(0, -0.50, 0.05), (0, 0.50, 0.05)], 0.11, 0.08, f, 0)
    for y in (-0.50, 0.50):
        beam([(-0.27, y, 0.05), (0.27, y, 0.05)], 0.09, 0.08, f, 0)
        sides(lambda s: foot((s * 0.26, y)))
    beam([(0, -0.06, 0.30), (0, -0.30, 0.70)], 0.09, 0.09, g, 0)
    cyl((0, -0.28, 0.66), (0, -0.33, 0.88), 0.024, CHROME())
    pad((0, -0.38, 0.93), (0.27, 0.24, 0.085), rot(x=4))
    pad((0, -0.20, 0.935), (0.13, 0.22, 0.07))
    beam([(0, 0.28, 0.62), (0, 0.36, 1.12)], 0.09, 0.09, g, 0)
    for s in (-1, 1):
        tube([(0, 0.34, 1.08), (s * 0.23, 0.28, 1.10), (s * 0.23, 0.02, 1.08), (s * 0.19, -0.02, 1.16)], 0.018, RUBBER(), 0.07)
        cyl((s * 0.10, 0.06, 0.34), (s * 0.15, 0.06 + s * 0.12, 0.34 - s * 0.10), 0.016, CHROME())
        box((s * 0.20, 0.06 + s * 0.12, 0.34 - s * 0.10), (0.10, 0.11, 0.03), RUBBER(), 0.01)
    console((0, 0.36, 1.26), 0.38, 0.27, 20)


@model("recumb", turn=-90, az=-56)
def recumbent():
    """recumbent bike: a real seat with a back, pedals in front, low console"""
    g = GRAPH()
    f = FRAME()
    cyl((-0.11, 0.48, 0.42), (0.11, 0.48, 0.42), 0.31, g, 0.05, 72)
    cyl((-0.116, 0.48, 0.42), (0.116, 0.48, 0.42), 0.11, STEEL(), 0.01)
    beam([(0, -0.78, 0.05), (0, 0.80, 0.05)], 0.14, 0.09, f, 0)
    for y in (-0.76, 0.78):
        beam([(-0.29, y, 0.05), (0.29, y, 0.05)], 0.09, 0.08, f, 0)
        sides(lambda s: foot((s * 0.28, y)))
    beam([(0, -0.56, 0.08), (0, -0.40, 0.40)], 0.12, 0.10, f, 0)
    pad((0, -0.34, 0.50), (0.44, 0.40, 0.10), rot(x=6))
    pad((0, -0.62, 0.84), (0.42, 0.09, 0.56), rot(z=180) @ rot(x=-20))
    beam([(0, -0.52, 0.42), (0, -0.70, 0.80)], 0.08, 0.05, f, 0)
    for s in (-1, 1):
        tube([(0, -0.36, 0.42), (s * 0.29, -0.36, 0.42), (s * 0.29, -0.24, 0.62)], 0.018, FRAME(), 0.08)
        grip((s * 0.29, -0.28, 0.58), (s * 0.29, -0.18, 0.70), 0.022)
        cyl((s * 0.11, 0.34, 0.40), (s * 0.16, 0.34 + s * 0.10, 0.40 - s * 0.10), 0.016, CHROME())
        box((s * 0.21, 0.34 + s * 0.10, 0.40 - s * 0.10), (0.10, 0.035, 0.12), RUBBER(), 0.01)
    beam([(0, 0.52, 0.64), (0, 0.40, 1.02)], 0.09, 0.09, g, 0)
    console((0, 0.38, 1.16), 0.40, 0.28, 16)


@model("row", turn=90, az=-62)
def rower():
    """rowing machine: air wheel, monorail, sliding seat, handle on its chain, foot plates"""
    g = GRAPH()
    f = FRAME()
    cyl((-0.10, 0.78, 0.36), (0.10, 0.78, 0.36), 0.30, g, 0.04, 72)
    for r in (0.10, 0.16, 0.22):
        torus((0.10, 0.78, 0.36), r, 0.006, STEEL(), (1, 0, 0))
        torus((-0.10, 0.78, 0.36), r, 0.006, STEEL(), (1, 0, 0))
    beam([(0, 0.56, 0.30), (0, -1.04, 0.36)], 0.09, 0.08, FRAMEH(), 0)
    beam([(0, -1.02, 0.34), (0, -1.02, 0.05)], 0.06, 0.06, f, 0)
    for y, w in ((-1.02, 0.24), (0.70, 0.30), (1.02, 0.30)):
        beam([(-w, y, 0.04), (w, y, 0.04)], 0.07, 0.06, f, 0)
        sides(lambda s: foot((s * w, y)))
    beam([(0, 0.70, 0.05), (0, 0.62, 0.30)], 0.06, 0.06, f, 0)
    pad((0, -0.42, 0.45), (0.33, 0.25, 0.07))
    box((0, -0.42, 0.40), (0.14, 0.22, 0.05), DARK(), 0.015)
    for s in (-1, 1):
        box((s * 0.13, 0.36, 0.34), (0.13, 0.32, 0.03), DARK(), 0.015, rot(x=42))
        box((s * 0.13, 0.34, 0.37), (0.14, 0.05, 0.02), _strap(), 0.006, rot(x=42))
        grip((s * 0.03, 0.30, 0.56), (s * 0.25, 0.26, 0.56), 0.019)
    cyl((0, 0.30, 0.56), (0, 0.62, 0.48), 0.006, CHROME(), 0)
    beam([(0, 0.70, 0.60), (0, 0.42, 0.98)], 0.05, 0.05, g, 0)
    console((0, 0.40, 1.02), 0.26, 0.24, 10)


# ================= small things and stations: portraits for the exercise lists =================
def portrait(name, **o):
    def deco(f):
        PORTRAIT[name] = f
        OPTS[name] = o
        return f
    return deco


@portrait("i-dumbbell", az=-30, el=28)
def i_dumbbell():
    dumbbell((-0.02, 0.10, 0.075), (1, 0.25, 0), 0.075, 0.085)
    dumbbell((0.02, -0.12, 0.075), (1, -0.1, 0), 0.075, 0.085)


@portrait("i-barbell", az=-52, el=22)
def i_barbell():
    olybar((0, 0, 0.225), 0.74, sizes=[0.225, 0.225, 0.17], sleeve=0.30)


@portrait("i-ezbar", az=-40, el=30)
def i_ezbar():
    z = 0.115
    tube([(-0.36, 0, z), (-0.24, 0, z), (-0.17, 0.05, z), (-0.07, -0.02, z), (0.07, -0.02, z), (0.17, 0.05, z), (0.24, 0, z), (0.36, 0, z)], 0.014, STEEL(), 0.03)
    for s in (-1, 1):
        cyl((s * 0.36, 0, z), (s * 0.58, 0, z), 0.024, CHROME(), 0.004)
        cyl((s * 0.36, 0, z), (s * 0.375, 0, z), 0.036, CHROME(), 0.004)
        plate((s * 0.40, 0, z), (1, 0, 0), 0.115, 0.035)
        plate((s * 0.44, 0, z), (1, 0, 0), 0.115, 0.035)


@portrait("i-plate", az=-30, el=16)
def i_plate():
    plate((0, 0, 0.225), (0.0, 1, 0.12), 0.225, 0.05)


@portrait("i-kettlebell", az=-24, el=18)
def i_kettlebell():
    kettlebell((0, 0, 0), 0.10)


@portrait("i-slamball", az=-30, el=22)
def i_slamball():
    ball((0, 0, 0.13), 0.13, RUBBER())
    for ax in ((0, 0, 1), (1, 0.2, 0), (0.2, 1, 0)):
        torus((0, 0, 0.13), 0.1295, 0.0035, _strap(), ax)


@portrait("i-trx", az=-30, el=6)
def i_trx():
    f = FRAME()
    beam([(-0.36, 0, 1.30), (0.36, 0, 1.30)], 0.07, 0.07, f, 0)
    torus((0, 0, 1.25), 0.045, 0.008, CHROME(), (0, 1, 0))
    for s in (-1, 1):
        beam([(0, 0, 1.20), (s * 0.10, 0, 0.62)], 0.012, 0.035, _strap(), 0, 0.003)
        box((s * 0.055, 0, 0.90), (0.03, 0.03, 0.05), STEEL(), 0.005)
        q = V((s * 0.10, 0, 0.62))
        tube([q, q + V((-0.07, 0, -0.15)), q + V((0.07, 0, -0.15)), q], 0.009, _strap(), 0)
        grip(q + V((-0.07, 0, -0.15)), q + V((0.07, 0, -0.15)), 0.019)


@portrait("i-pullup", az=-32, el=14)
def i_pullup():
    f = FRAMEH()
    for s in (-1, 1):
        beam([(s * 0.56, -0.40, 0.05), (s * 0.56, 0.40, 0.05)], 0.08, 0.08, f, 0)
        beam([(s * 0.56, 0.0, 0.05), (s * 0.56, 0.0, 2.10)], 0.08, 0.08, f, 0)
        beam([(s * 0.56, 0.36, 0.06), (s * 0.56, 0.0, 0.70)], 0.05, 0.05, f, 0)
        foot((s * 0.56, -0.38)); foot((s * 0.56, 0.38))
        grip((s * 0.34, 0, 2.08), (s * 0.18, 0, 2.08), 0.022)
    beam([(-0.56, 0.36, 0.05), (0.56, 0.36, 0.05)], 0.07, 0.07, f, 0)
    cyl((-0.56, 0, 2.08), (0.56, 0, 2.08), 0.018, CHROME())


@portrait("i-dip", az=-36, el=22)
def i_dip():
    f = FRAMEH()
    for s in (-1, 1):
        beam([(s * 0.30, 0.46, 0.05), (s * 0.30, -0.46, 0.05)], 0.08, 0.08, f, 0)
        beam([(s * 0.30, 0.34, 0.05), (s * 0.30, 0.30, 1.22), (s * 0.30, -0.36, 1.22)], 0.06, 0.06, f, 0.12)
        grip((s * 0.30, -0.02, 1.26), (s * 0.30, -0.38, 1.26), 0.026)
        foot((s * 0.30, -0.44)); foot((s * 0.30, 0.44))
    for z in (0.05, 0.70):
        beam([(-0.30, 0.335, z), (0.30, 0.335, z)], 0.07, 0.07, f, 0)
    tread((0, -0.10, 0.22), (0.54, 0.16, 0.03))


def pulley(z=0.74):
    f = FRAME()
    box((0, 0.02, z + 0.10), (0.10, 0.06, 0.16), DARK(), 0.02)
    cyl((-0.018, 0, z), (0.018, 0, z), 0.055, STEEL())
    cyl((0, -0.055, z), (0, -0.055, z - 0.22), 0.005, STEEL(), 0)
    ball((0, -0.055, z - 0.22), 0.016, RUBBER())
    torus((0, -0.055, z - 0.255), 0.022, 0.005, CHROME(), (1, 0, 0))
    return V((0, -0.055, z - 0.28))


@portrait("i-rope", az=-24, el=8)
def i_rope():
    p = pulley()
    r = _mat("ropem", (0.20, 0.20, 0.195), 0, 0.85, 0, 0.8, 90)
    for s in (-1, 1):
        tube([p + V((0, 0, 0.0)), p + V((s * 0.05, 0, -0.05)), p + V((s * 0.13, 0, -0.34))], 0.016, r, 0.04)
        cyl(p + V((s * 0.128, 0, -0.33)), p + V((s * 0.146, 0, -0.40)), 0.028, RUBBER(), 0.01)


@portrait("i-vbar", az=-24, el=10)
def i_vbar():
    p = pulley()
    tube([p + V((-0.24, 0, -0.10)), p + V((0, 0, -0.01)), p + V((0.24, 0, -0.10))], 0.014, CHROME(), 0.03)
    sides(lambda s: grip(p + V((s * 0.08, 0, -0.045)), p + V((s * 0.24, 0, -0.10)), 0.019))


@portrait("i-curlbar", az=-24, el=26)
def i_curlbar():
    """low pulley: the bar comes up from the floor"""
    box((0, 0.05, 0.05), (0.34, 0.24, 0.08), DARK(), 0.02)
    cyl((-0.018, 0, 0.12), (0.018, 0, 0.12), 0.055, STEEL())
    cyl((0, -0.05, 0.13), (0, -0.05, 0.44), 0.005, STEEL(), 0)
    torus((0, -0.05, 0.46), 0.022, 0.005, CHROME(), (1, 0, 0))
    cyl((-0.27, -0.05, 0.50), (0.27, -0.05, 0.50), 0.014, CHROME())
    sides(lambda s: grip((s * 0.07, -0.05, 0.50), (s * 0.26, -0.05, 0.50), 0.019))
