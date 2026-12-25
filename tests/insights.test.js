// Browser tests for muscle ranks and recovery. Run on http://localhost:8000:
//   (await import('/tests/insights.test.js?'+Date.now())).run()
const {groupRank, strengthRank, strengthOf, overall, e1rm, recovery, figMix, figBuild, figLevels, figure, loadW, catalog} = window.ironLevelInsights;

const S = o => JSON.stringify(o);
const eq = (a, b) => S(a) === S(b);
const G = {bench:"chest", squat:"legs", row:"back", curl:"arms"};
const gOf = id => G[id];
const wk = (date, ...ex) => ({id:date+ex.join(), date, exercises: ex.map(e => ({ex:e, sets:[{w:"50",r:"5"}]}))});

const same = v => Object.fromEntries(["chest","back","legs","shoulders","arms","core"].map(k => [k, v]));
const wishes = (...a) => JSON.parse(figure(...a).match(/data-fig="([^"]+)"/)[1].replace(/&quot;/g,'"'));

const cases = {
  "strength-standard": () => strengthOf("bench", 120, 80, "m") === 1 && Math.abs(strengthOf("bench", 60, 80, "m") - .5) < 1e-9,
  /* the ratio alone would put the heavy man far below the light one */
  "strength-fair-by-bodyweight": () => { const light = strengthOf("bench", 65, 65, "m"), heavy = strengthOf("bench", 120, 120, "m"); return heavy > light && heavy - light < .2 || [light, heavy]; },
  "strength-fair-by-sex": () => strengthOf("bench", 60, 65, "f") > strengthOf("bench", 60, 65, "m"),
  "strength-pull-up-starts-low": () => { const v = strengthOf("pull", 80, 80, "m"); return v > .35 && v < .5 || v; },
  "strength-isolation-is-capped": () => strengthOf("lat-r", 60, 80, "m") === .74 && strengthOf("ohp", 90, 80, "m") === 1,
  "strength-of-arms-is-not-capped": () => strengthOf("curl", 60, 80, "m") === 1,
  "big-groups-count-twice": () => Math.abs(overall({legs: 1}) - 2 / 9) < 1e-9 && Math.abs(overall({arms: 1}) - 1 / 9) < 1e-9 && overall({}) === 0,
  "max-stops-at-15-reps": () => e1rm(60, 15) === e1rm(60, 100) && e1rm(60, 1) === 60 && e1rm(60, 0) === 0,
  "rank-zero": () => { const r = groupRank(0); return r.name === "Бронза" && r.next === "Серебро" && r.toNext === 35 && r.pct === 0 || r; },
  "rank-edges": () => [[.349,"Бронза"],[.35,"Серебро"],[.55,"Золото"],[.75,"Платина"],[.9,"Элита"]].every(([v,n]) => groupRank(v).name === n) || [.349,.35,.55,.75,.9].map(v => groupRank(v).name),
  "rank-mid": () => { const r = groupRank(.6); return r.name === "Золото" && r.next === "Платина" && r.toNext === 15 && r.pct === 25 || r; },
  "rank-top": () => { const r = groupRank(1); return r.name === "Элита" && r.next === null && r.toNext === 0 && r.pct === 100 || r; },
  "rank-steps": () => {
    const at = p => { const r = strengthRank(p / 100); return r.name + r.step; };
    const got = [0, 12, 23, 34, 35, 54, 55, 62, 68, 74, 75, 89, 90, 100].map(at);
    const want = ["Бронза1","Бронза2","Бронза3","Бронза3","Серебро1","Серебро3","Золото1","Золото2","Золото3","Золото3","Платина1","Платина3","Элита0","Элита0"];
    return got.join() === want.join() || got;
  },
  "rank-next-step": () => {
    const a = strengthRank(.55), b = strengthRank(.7), c = strengthRank(.88);
    return a.next === "Золото" && a.nextStep === 2 && a.toNext === 7 && b.next === "Платина" && b.nextStep === 1 && b.toNext === 5
      && c.next === "Элита" && c.nextStep === 0 && c.toNext === 2 || [a, b, c];
  },
  /* the whole way from 0 to 100: a step never goes back, and the promised points lead exactly to the next step */
  "rank-climbs": () => {
    const bad = []; let last = -1;
    for (let p = 0; p <= 100; p++) {
      const r = strengthRank(p / 100), n = r.i * 3 + r.step; if (n < last) bad.push(p); last = n;
      if (r.next) { const q = strengthRank((p + r.toNext) / 100), was = strengthRank((p + r.toNext - 1) / 100);
        if (q.name !== r.next || q.step !== r.nextStep || was.name !== r.name || was.step !== r.step) bad.push([p, r.toNext]); }
    }
    return bad.length === 0 || bad;
  },
  "rank-clamps": () => groupRank(-1).name === "Бронза" && groupRank(2).name === "Элита",
  "rec-empty": () => { const r = recovery([], "2026-10-22", gOf); return r.days === null && r.fresh === 6 && r.recovering.size === 0 || {...r, recovering:[...r.recovering]}; },
  "rec-today": () => { const r = recovery([wk("2026-10-22","bench")], "2026-10-22", gOf); return r.days === 0 && eq([...r.recovering], ["chest"]) && r.fresh === 5 || {...r, recovering:[...r.recovering]}; },
  "rec-yesterday-still-recovering": () => { const r = recovery([wk("2026-10-21","squat","row")], "2026-10-22", gOf); return r.days === 1 && r.recovering.has("legs") && r.recovering.has("back") && r.fresh === 4 || {...r, recovering:[...r.recovering]}; },
  "rec-two-days-fresh": () => { const r = recovery([wk("2026-10-20","squat")], "2026-10-22", gOf); return r.days === 2 && r.recovering.size === 0 && r.fresh === 6 || {...r, recovering:[...r.recovering]}; },
  "rec-latest-wins": () => { const r = recovery([wk("2026-10-10","curl"), wk("2026-10-19","bench")], "2026-10-22", gOf); return r.days === 3 || r; },
  "rec-unknown-ex": () => { const r = recovery([wk("2026-10-22","gone")], "2026-10-22", gOf); return r.days === 0 && r.recovering.size === 0 && r.fresh === 6 || {...r, recovering:[...r.recovering]}; },
  "rec-month-boundary": () => recovery([wk("2026-09-30","bench")], "2026-10-01", gOf).days === 1,
  // the character: strength picks two neighbouring pictures and their shares
  "fig-mix-ends": () => eq(figMix(0), {i:0, f:0}) && eq(figMix(1), {i:2, f:1}) || [figMix(0), figMix(1)],
  "fig-mix-clamps": () => eq(figMix(-1), figMix(0)) && eq(figMix(7), figMix(1)) && eq(figMix(NaN), figMix(0)),
  "fig-mix-grows": () => { const l = x => { const m = figMix(x); return m.i + m.f }; return [.1,.3,.5,.65,.9].every((x, i, a) => !i || l(x) > l(a[i-1])) && Math.abs(l(.5) - 1.5) < 1e-9; },
  /* the build follows weight and height */
  "build-grows-with-weight": () => { const at = w => { const b = figBuild("m", w, 178, .4); return b.i + b.f }; const a = [50, 60, 70, 80, 90, 105, 120, 160].map(at); return a.every((x, i) => !i || x >= a[i-1]) && a[0] === 0 && at(120) > at(90) && at(90) > at(80) && a[7] === 3 || a; },
  "build-falls-with-height": () => { const at = h => { const b = figBuild("f", 65, h, .4); return b.i + b.f }; return at(155) > at(165) && at(165) > at(180) || [at(155), at(165), at(180)]; },
  "average-man-is-near-the-plain-body": () => { const b = figBuild("m", 76, 178, .4); const at = b.i + b.f; return at > .9 && at < 1.1 || b; },
  "light-but-strong-is-not-thinner": () => { const x = v => { const b = figBuild("m", 65, 178, v); return b.i + b.f }; return x(1) <= x(0) || [x(0), x(1)]; },
  "build-without-numbers": () => [[undefined, null], [0, 0], ["abc", "x"], [80, 1], [NaN, 500]].every(([w, h]) => { const b = figBuild("f", w, h, .3); return b.i >= 0 && b.i <= 2 && b.f >= 0 && b.f <= 1; }) && eq(figBuild("m", null, null, .3), figBuild("m", 78, 178, .3)),
  "build-share-is-never-out-of-range": () => { for (const s of "mf") for (let w = 30; w < 220; w += 3) for (const v of [0, .5, 1]) { const b = figBuild(s, w, 172, v); if (!(b.i >= 0 && b.i <= 2 && b.f >= 0 && b.f <= 1)) return b; } return true; },
  /* what the body shows follows the rank, a group goes part of the way to its own strength */
  "level-is-the-rank": () => [0, .2, .5, .84, 1].every(v => { const l = figLevels(same(v)); return l.m === v && l.g.every(x => x === v); }),
  "level-group-stands-out-a-little": () => { const l = figLevels({...same(.4), arms:.9}), [chest,,,, arms] = l.g; return l.m > .4 && l.m < .5 && arms > l.m && arms < .9 && chest < l.m && chest > .35 || l; },
  "level-belly-follows-the-whole-body": () => { const l = figLevels({...same(.8), core:0}); return l.g[5] > .45 && l.g[5] < l.m || l; },
  "level-nothing-trained": () => eq(figLevels({}), {m:0, g:[0,0,0,0,0,0]}) && eq(figLevels({chest:"x", legs:-3}), {m:0, g:[0,0,0,0,0,0]}),
  "same-weight-other-rank-other-body": () => { const at = v => wishes("m", same(v), {bw:60, height:172}), a = at(.1), b = at(.9); return a.m === .1 && b.m === .9 && !eq(a.g, b.g) || [a, b]; },
  "same-rank-other-weight-other-body": () => { const at = w => wishes("m", same(.5), {bw:w, height:178}), a = at(60), b = at(95); return eq(a.g, b.g) && a.b.i + a.b.f < b.b.i + b.b.f || [a, b]; },
  "fig-wishes": () => { const g = {chest:.5, legs:2}, k = wishes("f", g, {worked:new Set(["legs"]), lag:"core", view:"back"}), l = figLevels(g);
    return eq(k, {s:"f", v:"back", m:l.m, g:l.g, b:figBuild("f", null, null, l.m), w:["legs"], l:"core"}) || k; },
  "fig-lag-hidden-when-worked": () => figure("m", {}, {worked:new Set(["arms"]), lag:"arms"}).includes("&quot;l&quot;:&quot;&quot;"),
  // catalog checked against the gym videos
  "load-plain": () => loadW("bench", {w:"80"}, 80) === 80,
  "load-bodyweight": () => loadW("pull", {w:"10"}, 80) === 90,
  "load-assisted": () => loadW("as-pull", {w:"20"}, 80) === 60,
  "load-assisted-clamps": () => loadW("as-dip", {w:"120"}, 80) === 0,
  "catalog-new-ids": () => ["as-pull","as-dip","declbb","s360-kbs","s360-gob","s360-trx","s360-slam","sled"].every(id => catalog.some(e => e.id === id)) || catalog.map(e => e.id),
  "catalog-ids-unique": () => new Set(catalog.map(e => e.id)).size === catalog.length,
  "catalog-func-zone": () => catalog.filter(e => e.z === "func").length === 5,
  "map-spots-known-ids": () => { const bad = window.ironLevelMap.spots.flatMap(s => s.ex === "cable" ? [] : s.ex).filter(id => !catalog.some(e => e.id === id)); return bad.length === 0 || bad; },
};

export async function run() {
  return Object.entries(cases).map(([name, fn]) => {
    try { const v = fn(); return {name, pass: v === true, detail: v === true ? "" : S(v)}; }
    catch (e) { return {name, pass: false, detail: String(e)}; }
  });
}
