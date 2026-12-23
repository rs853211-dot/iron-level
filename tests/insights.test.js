// Browser tests for muscle ranks and recovery. Run on http://localhost:8000:
//   (await import('/tests/insights.test.js?'+Date.now())).run()
const {groupRank, recovery, figMix, figure, loadW, catalog} = window.ironLevelInsights;

const S = o => JSON.stringify(o);
const eq = (a, b) => S(a) === S(b);
const G = {bench:"chest", squat:"legs", row:"back", curl:"arms"};
const gOf = id => G[id];
const wk = (date, ...ex) => ({id:date+ex.join(), date, exercises: ex.map(e => ({ex:e, sets:[{w:"50",r:"5"}]}))});

const cases = {
  "rank-zero": () => { const r = groupRank(0); return r.name === "Бронза" && r.next === "Серебро" && r.toNext === 25 && r.pct === 0 || r; },
  "rank-edges": () => [[.249,"Бронза"],[.25,"Серебро"],[.5,"Золото"],[.7,"Платина"],[.9,"Элита"]].every(([v,n]) => groupRank(v).name === n) || [.249,.25,.5,.7,.9].map(v => groupRank(v).name),
  "rank-mid": () => { const r = groupRank(.6); return r.name === "Золото" && r.next === "Платина" && r.toNext === 10 && r.pct === 50 || r; },
  "rank-top": () => { const r = groupRank(1); return r.name === "Элита" && r.next === null && r.toNext === 0 && r.pct === 100 || r; },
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
  "fig-wishes": () => { const k = JSON.parse(figure("f", {chest:.5, legs:2}, {worked:new Set(["legs"]), lag:"core", view:"back"}).match(/data-fig="([^"]+)"/)[1].replace(/&quot;/g,'"'));
    return eq(k, {s:"f", v:"back", g:[.5,0,1,0,0,0], w:["legs"], l:"core"}) || k; },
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
