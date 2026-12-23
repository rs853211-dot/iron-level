"""python render.py OUTDIR [name …] — renders <name>-top.png and <name>-side.png and prints footprints as JSON lines"""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit, models

out, names = sys.argv[1], sys.argv[2:] or list(dict.fromkeys(list(models.MODELS) + list(models.PORTRAIT)))
os.makedirs(out, exist_ok=True)
for n in names:
    o, t = models.OPTS.get(n, {}), time.time()
    rec = {"name": n}
    if n in models.MODELS:
        kit.reset()
        models.MODELS[n]()
        if o.get("turn"):
            kit.turn(o["turn"])
        rec["top"] = kit.shoot_top(f"{out}/{n}-top.png", int(os.environ.get("PPM", o.get("ppm", 216))), samples=int(os.environ.get("S", 40)))
    kit.reset()
    models.PORTRAIT.get(n, models.MODELS.get(n))()
    kit.shoot_side(f"{out}/{n}-side.png", int(os.environ.get("PX", 440)), o.get("az", -38), o.get("el", 24), samples=int(os.environ.get("S", 40)))
    rec["s"] = round(time.time() - t, 1)
    print("@@" + json.dumps(rec), flush=True)
