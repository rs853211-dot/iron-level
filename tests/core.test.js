// Tests for the game rules (derive) and for loading stored data. Run like the other tests:
//   (await import('/tests/core.test.js?'+Date.now())).run()   or   node tests/run-node.mjs
const {derive, cleanLoaded, GROUP_KEYS, XP, levelNeed, cleanSchedule, schedOf, isoWd, calPlan, setProfile} = window.ironLevelCore;

const P = {name:"Тест", sex:"m", bw:80, gym:"X", hidden:[], custom:[], createdAt:"2026-01-01"};
const eq = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const D0 = () => { const d = new Date(); const z = n => String(n).padStart(2, "0"); return d.getFullYear() + "-" + z(d.getMonth() + 1) + "-" + z(d.getDate()) };
const add = (k, n) => { const [y, m, d] = k.split("-").map(Number); const x = new Date(y, m - 1, d + n); const z = v => String(v).padStart(2, "0"); return x.getFullYear() + "-" + z(x.getMonth() + 1) + "-" + z(x.getDate()) };
const set = (w, r) => ({w:String(w), r:String(r)});
// 2026-10-05 is a Monday: workouts on 5 and 6 October fall in one week, on 12 October in the next
const wk = (id, date, ...ex) => ({id, date, t:1, exercises: ex.map(([e, ...s]) => ({ex:e, sets:s}))});

const cases = {
  "no-workouts": () => { const d = derive(P, []); return d.xp === 0 && d.level === 1 && d.prs === 0 || d; },
  "one-set-pays-only-the-set": () => {
    // too short for the bonus of a finished workout, and no record to beat yet
    const d = derive(P, [wk("a", "2026-10-05", ["row", set(60, 8)])]);
    return d.xp === XP.set && d.prs === 0 || d.xp;
  },
  "finished-workout-xp": () => {
    const d = derive(P, [wk("a", "2026-10-05", ["row", set(60, 8), set(60, 8), set(60, 8)])]);
    return d.xp === 3 * XP.set + XP.done && d.perW.a.done === true || d.perW.a;
  },
  "pr-bonus": () => {
    const d = derive(P, [wk("a", "2026-10-05", ["row", set(60, 8)]), wk("b", "2026-10-06", ["row", set(70, 8)])]);
    return d.prs === 1 && d.perW.b.nPR === 1 && d.perW.b.xp === XP.set + XP.pr || d.perW;
  },
  "pr-once-per-exercise": () => {
    // every set beats the one before, it is still one record
    const d = derive(P, [wk("a", "2026-10-05", ["row", set(60, 8)]), wk("b", "2026-10-06", ["row", set(65, 8), set(70, 8)], ["row", set(75, 8)])]);
    return d.prs === 1 && eq(d.perW.b.prs, ["row"]) || d.perW.b;
  },
  "pr-needs-a-real-step": () => {
    const at = w => derive(P, [wk("a", "2026-10-05", ["row", set(100, 8)]), wk("b", "2026-10-06", ["row", set(w, 8)])]).prs;
    return at(100.4) === 0 && at(101) === 1 || [at(100.4), at(101)];
  },
  "reps-above-15-are-no-record": () => derive(P, [wk("a", "2026-10-05", ["row", set(60, 15)]), wk("b", "2026-10-06", ["row", set(60, 40)])]).prs === 0,
  "warm-up-pays-nothing": () => {
    // 40 × 10 is 53 kg for one rep, 80 × 8 is 101 kg: below 70 %
    const d = derive(P, [wk("a", "2026-10-05", ["row", set(40, 10), set(80, 8)])]);
    return d.perW.a.nSets === 2 && d.perW.a.nWork === 1 && d.xp === XP.set || d.perW.a;
  },
  "light-again-after-a-long-break": () => {
    // measured against the last 90 days: a comeback with light weights is work again
    const ws = date => [wk("a", "2026-01-05", ["row", set(100, 8)]), wk("b", date, ["row", set(50, 8)])];
    return derive(P, ws("2026-01-12")).perW.b.nWork === 0 && derive(P, ws("2026-06-01")).perW.b.nWork === 1;
  },
  "sets-taper-over-the-week": () => {
    const many = n => Array.from({length: n}, () => set(60, 8));
    const d = derive(P, [wk("a", "2026-10-05", ["row", ...many(15)]), wk("b", "2026-10-06", ["row", ...many(15)]), wk("c", "2026-10-12", ["row", ...many(5)])]);
    return d.perW.a.xpSets === 10 * XP.set + 5 * XP.half && d.perW.b.xpSets === 5 * XP.half && d.perW.c.xpSets === 5 * XP.set || d.perW;
  },
  "split-day-pays-once": () => {
    const s3 = [set(60, 8), set(60, 8), set(60, 8)];
    const d = derive(P, [wk("a", "2026-10-05", ["bench", ...s3]), wk("b", "2026-10-05", ["bench", ...s3])]);
    return d.perW.a.done && !d.perW.b.done && !d.perW.b.questDone && d.weekCount["2026-10-05"] === 1 || d.perW;
  },
  "lighter-set-no-pr": () => {
    const d = derive(P, [wk("a", "2026-10-05", ["row", set(70, 8)]), wk("b", "2026-10-06", ["row", set(60, 8)])]);
    return d.prs === 0 || d.prs;
  },
  "empty-reps-no-xp": () => {
    const d = derive(P, [wk("a", "2026-10-05", ["row", set(60, 0), set(60, 8)])]);
    return d.perW.a.nSets === 1 || d.perW.a;
  },
  "week-bonus-by-day": () => {
    const s3 = [set(60, 8), set(60, 8), set(60, 8)];
    const d = derive(P, [5, 6, 7, 8].map(n => wk("d" + n, "2026-10-0" + n, ["row", ...s3])));
    const got = [5, 6, 7, 8].map(n => d.perW["d" + n].weekXp);
    return eq(got, [0, XP.week[2], XP.week[3], 0]) || got;
  },
  "level-curve": () => levelNeed(1) === 100 && levelNeed(2) === 150 && levelNeed(10) === 550,
  "level-up": () => {
    // 10 full and 10 half sets plus the finished workout: 100+ XP gets level 2
    const sets = Array.from({length:20}, () => set(50, 10));
    const d = derive(P, [wk("a", "2026-10-05", ["row", ...sets])]);
    return d.xp >= 100 && d.level === 2 || {xp:d.xp, level:d.level};
  },
  "delete-lowers-xp": () => {
    const ws = [wk("a", "2026-10-05", ["row", set(60, 8)]), wk("b", "2026-10-06", ["row", set(70, 8)])];
    return derive(P, ws.slice(0, 1)).xp < derive(P, ws).xp;
  },
  "streak-two-weeks": () => {
    const ws = [wk("a", "2026-10-05", ["row", set(60, 8)]), wk("b", "2026-10-06", ["row", set(60, 8)]),
                wk("c", "2026-10-12", ["row", set(60, 8)]), wk("d", "2026-10-13", ["row", set(60, 8)])];
    return derive(P, ws).cum.streak === 2 || derive(P, ws).cum.streak;
  },
  "unknown-exercise-ignored": () => {
    const d = derive(P, [wk("a", "2026-10-05", ["gone-id", set(60, 8)])]);
    return d.xp === 0 && d.prs === 0 || d.xp;
  },
  "bench-achievement-barbell": () => !!derive(P, [wk("a", "2026-10-05", ["bench", set(100, 1)])]).unlocked.b100,
  "bench-achievement-plate-loaded": () => !!derive(P, [wk("a", "2026-10-05", ["hs-bench", set(100, 1)])]).unlocked.b100,
  "bench-achievement-needs-100": () => !derive(P, [wk("a", "2026-10-05", ["hs-bench", set(99, 1)])]).unlocked.b100,
  "bench-bodyweight-achievement": () => !!derive(P, [wk("a", "2026-10-05", ["hs-bench", set(80, 1)])]).unlocked.bbw,
  "level-ignores-the-weight": () => {
    // the same work with twice the weight: same XP, higher rank
    const at = w => derive(P, [wk("a", "2026-10-05", ["bench", set(w, 8), set(w, 8), set(w, 8)])]);
    return at(40).xp === at(80).xp && at(80).score > at(40).score;
  },
  "rank-achievement": () => {
    const lifts = k => wk("a", "2026-10-05", ["bench", set(120 * k, 1)], ["row", set(104 * k, 1)], ["squat", set(160 * k, 1)], ["ohp", set(76 * k, 1)], ["curl", set(60 * k, 1)], ["cable-cr", set(88 * k, 1)]);
    const low = derive(P, [lifts(.4)]).unlocked, high = derive(P, [lifts(.8)]).unlocked;
    return !!low.r35 && !low.r55 && !!high.r75 || [low, high];
  },
  "preview-leaves-the-log-alone": () => {
    const ws = [wk("a", "2026-10-05", ["row", set(60, 8)])];
    derive(P, ws); return ws.length === 1;
  },
  "group-keys": () => GROUP_KEYS.length === 6 || GROUP_KEYS,

  // calendar: which program day falls on which date
  "iso-weekday": () => isoWd("2026-10-05") === 1 && isoWd("2026-10-11") === 7 && isoWd("2026-11-03") === 2,
  "schedule-clean": () => eq(cleanSchedule([5, 1, 1, 9, 0, "3", 3]), [1, 3, 5]) && cleanSchedule("x") === null && cleanSchedule(undefined) === null,
  "schedule-defaults": () => eq(schedOf({program:"ppl"}), [1,3,5]) && eq(schedOf({program:"ul"}), [1,2,4,5]) && eq(schedOf({program:"fb"}), [1,3,5]) && eq(schedOf({program:null}), []) || schedOf({program:"fb"}),
  "schedule-own-choice": () => eq(schedOf({program:"ppl", schedule:[2,6]}), [2,6]),
  "plan-cycles-days": () => {
    setProfile({...P, program:"ppl", schedule:[1,2,3,4,5,6,7]}, []);
    const now = D0(), plan = calPlan(add(now, 6)), ks = Object.keys(plan).sort();
    return ks.length === 7 && ks[0] === now && eq(ks.map(k => plan[k]), ["push","pull","legs","push","pull","legs","push"]) || plan;
  },
  "plan-skips-done-today": () => {
    const now = D0();
    setProfile({...P, program:"ppl", schedule:[1,2,3,4,5,6,7]}, [{id:"t", date:now, t:1, prog:"ppl", day:"push", exercises:[{ex:"row", sets:[set(60, 8)]}]}]);
    const plan = calPlan(add(now, 2)); return !(now in plan) && plan[add(now, 1)] === "pull" && plan[add(now, 2)] === "legs" || plan;
  },
  "plan-only-scheduled-weekdays": () => {
    setProfile({...P, program:"ppl", schedule:[2,5]}, []);
    const plan = calPlan(add(D0(), 20)); const ks = Object.keys(plan);
    return ks.length >= 5 && ks.every(k => [2,5].includes(isoWd(k))) || plan;
  },
  "plan-none-without-program": () => { setProfile({...P, program:null}, []); return Object.keys(calPlan(add(D0(), 10))).length === 0; },
  "plan-none-without-days": () => { setProfile({...P, program:"ppl", schedule:[]}, []); return Object.keys(calPlan(add(D0(), 10))).length === 0; },
  "plan-own-program": () => {
    setProfile({...P, program:"p-x", programs:[{id:"p-x", n:"X", days:[{id:"a", n:"A", sl:[]}, {id:"b", n:"B", sl:[]}]}], schedule:[1,2,3,4,5,6,7]}, []);
    const plan = calPlan(add(D0(), 3)); return eq(Object.keys(plan).sort().map(k => plan[k]), ["a","b","a","b"]) || plan;
  },

  // stored data is untrusted
  "load-null": () => { const r = cleanLoaded(null); return r.profile === null && r.workouts.length === 0 || r; },
  "load-wrong-types": () => { const r = cleanLoaded({profile:"x", workouts:"y"}); return r.profile === null && r.workouts.length === 0 || r; },
  "load-array-as-profile": () => cleanLoaded({profile:[], workouts:[]}).profile === null,
  "load-drops-bad-workouts": () => {
    const good = wk("ok", "2026-10-05", ["row", set(60, 8)]);
    const r = cleanLoaded({profile:P, workouts:[good, null, 5, {id:1, date:"2026-10-05"}, {id:"x", date:"05.10.2026"}, {id:"y"}]});
    return r.workouts.length === 1 && r.workouts[0].id === "ok" || r.workouts;
  },
  "load-keeps-profile": () => cleanLoaded({profile:P, workouts:[]}).profile.name === "Тест",
};

export async function run() {
  return Object.entries(cases).map(([name, fn]) => {
    try { const v = fn(); return {name, pass: v === true, detail: v === true ? "" : JSON.stringify(v)}; }
    catch (e) { return {name, pass: false, detail: String(e)}; }
  });
}
