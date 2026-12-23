// Tests for the weight plan: when to add weight, what is filled in. Run like the other tests:
//   (await import('/tests/plan.test.js?'+Date.now())).run()   or   node tests/run-node.mjs
const {setProfile} = window.ironLevelCore;
const {repRange, rangeFor, nextPlan, rowsAt, repsAt, stepFor, planSets, planText} = window.ironLevelPlan;

const P = {name:"Тест", sex:"m", bw:80, gym:"X", hidden:[], custom:[], createdAt:"2026-01-01"};
const eq = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const ago = n => { const d = new Date(); d.setDate(d.getDate() - n); const z = v => String(v).padStart(2, "0"); return d.getFullYear() + "-" + z(d.getMonth() + 1) + "-" + z(d.getDate()) };
/* log(id, [days ago, "weight×reps", …], …): newest session last or first, the app sorts */
const log = (id, ...ss) => setProfile(P, ss.map(([n, ...sets], i) => ({id:"w" + i, date:ago(n), t:1, exercises:[{ex:id, sets:sets.map(x => { const [w, r] = x.split("×"); return {w, r}; })}]})));
const plan = (id, reps, ...ss) => { log(id, ...ss); const p = nextPlan(id, reps); return p; };
const is = (p, kind, w, alt) => p.kind === kind && p.w === w && (alt === undefined || p.alt === alt) || {kind:p.kind, w:p.w, alt:p.alt, need:p.need};

const cases = {
  "range-from-text": () => eq([repRange("6–8"), repRange("5"), repRange("12+"), repRange(" 10-12"), repRange(""), repRange(undefined)], [[6,8],[5,5],[12,15],[10,12],null,null]),
  "range-by-kind": () => { setProfile(P, []); return eq([rangeFor("bench"), rangeFor("curl"), rangeFor("lat-r")], [[6,10],[10,15],[10,15]]); },
  "range-from-own-program": () => { setProfile({...P, program:"ppl"}, []); return eq(rangeFor("bench"), [6,8]) && eq(rangeFor("bench", "3–5"), [3,5]); },

  "new-exercise": () => { const p = plan("bench", "6–8"); return p.kind === "new" && eq(planSets("bench", "6–8", 3), [{w:"",r:""},{w:"",r:""},{w:"",r:""}]) || p; },
  "up-when-all-sets-reach-the-top": () => is(plan("bench", "6–8", [3, "60×8", "60×8", "60×8"]), "up", 62.5, 60),
  "hold-when-one-set-is-short": () => is(plan("bench", "6–8", [3, "60×8", "60×8", "60×7"]), "hold", 60, null),
  "warm-up-does-not-hold-back": () => is(plan("bench", "6–8", [3, "40×5", "60×8", "60×8"]), "up", 62.5),
  "back-off-set-has-to-reach-it-too": () => is(plan("bench", "6–8", [3, "60×8", "55×6"]), "hold", 60),
  "only-the-last-session-counts": () => is(plan("bench", "6–8", [9, "60×8", "60×8"], [3, "62.5×6", "62.5×6"]), "hold", 62.5),
  "legs-take-a-bigger-step": () => is(plan("squat", "6–8", [3, "100×8", "100×8"]), "up", 105),
  "counterweight-goes-down": () => is(plan("as-pull", "6–8", [3, "20×8", "20×8"]), "up", 15, 20),
  "no-counterweight-left": () => { const p = plan("as-pull", "6–8", [3, "0×9", "0×9"]); return p.kind === "hold" && p.w === 0 && p.need === 10 || p; },
  "pull-ups-start-with-extra-weight": () => is(plan("pull", "6–8", [3, "0×8", "0×8"]), "up", 2.5, 0),
  "logged-without-weight-asks-for-reps": () => { const p = plan("cable-cr", "10–12", [3, "0×12", "0×12"]); return p.kind === "hold" && p.need === 13 || p; },
  /* 10 → 12 kg is 20 %: two more reps first */
  "light-dumbbell-needs-two-more-reps": () => { const a = plan("lat-r", "10–12", [3, "10×12", "10×12"]), b = plan("lat-r", "10–12", [3, "10×14", "10×14"]); return a.kind === "hold" && a.need === 14 && b.kind === "up" && b.w === 12 || [a, b]; },

  /* 45 → 50 kg: fine from 15 reps down to 10, too much from 8 */
  "step-is-weighed-against-the-range": () => { const a = plan("cable-cr", "10–15", [3, "45×15", "45×15"]), b = plan("lf-lat", "6–8", [3, "45×8", "45×8"]), c = plan("bench", "5", [3, "60×5", "60×5"]); return a.kind === "up" && a.w === 50 && b.need === 10 && c.kind === "up" && c.w === 62.5 || [a, b, c]; },

  "stall-after-three": () => is(plan("bench", "6–8", [9, "60×7", "60×7", "60×6"], [6, "60×7", "60×6", "60×6"], [3, "60×7", "60×7", "60×6"]), "stall", 60, 55),
  "no-stall-while-reps-grow": () => is(plan("bench", "6–8", [9, "60×6", "60×6", "60×6"], [6, "60×7", "60×6", "60×6"], [3, "60×7", "60×7", "60×6"]), "hold", 60),
  "no-stall-right-after-more-weight": () => is(plan("bench", "6–8", [9, "57.5×8", "57.5×8"], [6, "60×6", "60×6"], [3, "60×6", "60×6"]), "hold", 60),
  "no-stall-from-fewer-sets": () => is(plan("bench", "6–8", [9, "60×7", "60×7", "60×6"], [6, "60×7", "60×7"], [3, "60×8", "60×7"]), "hold", 60),
  "lighter-after-a-break": () => is(plan("bench", "6–8", [40, "60×8", "60×8"]), "back", 55, 60),
  "no-break-after-three-weeks": () => is(plan("bench", "6–8", [21, "60×8", "60×8"]), "up", 62.5),
  "max-attempt-is-not-the-next-weight": () => { const p = plan("bench", "6–8", [3, "100×1"]); return p.kind === "heavy" && p.w === 80 && p.alt === 100 || p; },
  "one-rep-short-is-not-too-heavy": () => is(plan("bench", "6–8", [3, "62.5×5", "62.5×4"]), "hold", 62.5),

  "step-learned-from-the-log": () => { log("lf-row", [9, "42×8"], [3, "49×8"]); const a = stepFor("lf-row"); log("lf-row", [9, "40×8"], [3, "60×8"]); const b = stepFor("lf-row"); log("dbsp", [9, "14×8"], [3, "15×8"]); return a === 7 && b === 5 && stepFor("dbsp") === 1 || [a, b, stepFor("dbsp")]; },

  "weights-are-filled-in": () => { log("bench", [3, "40×10", "60×8", "60×7"]); return eq(planSets("bench", "6–8", 3), [{w:"40",r:""},{w:"60",r:""},{w:"60",r:""}]) || planSets("bench", "6–8", 3); },
  "more-weight-leaves-the-warm-up": () => { log("bench", [3, "40×10", "60×8", "60×8"]); return eq(planSets("bench", "6–8", 4).map(s => s.w), ["40","62.5","62.5","62.5"]) || planSets("bench", "6–8", 4); },
  "back-off-moves-along": () => { const p = plan("bench", "6–8", [3, "60×8", "50×8"]); return eq(rowsAt(p, p.w, 2), ["62.5","52.5"]) || rowsAt(p, p.w, 2); },
  "grey-reps-are-last-time": () => { const p = plan("bench", "6–8", [3, "60×8", "60×7", "60×6"]); return eq([0,1,2,3].map(j => repsAt(p, j, "60")), [8,7,6,6]); },
  "grey-reps-follow-the-weight": () => { const p = plan("bench", "6–8", [3, "60×8", "60×8"]); const up = repsAt(p, 0, "62.5"), down = repsAt(p, 0, "50"); return up === 6 && down === 8 && repsAt(p, 0, "") === "" || [up, down, repsAt(p, 0, "")]; },
  "every-kind-has-a-text": () => {
    const all = [plan("bench", "6–8"), plan("bench", "6–8", [3, "60×8"]), plan("bench", "6–8", [3, "60×7"]), plan("bench", "6–8", [40, "60×7"]), plan("bench", "6–8", [3, "100×1"]),
      plan("bench", "6–8", [9, "60×7"], [6, "60×7"], [3, "60×7"]), plan("as-pull", "6–8", [3, "20×8"]), plan("pull", "6–8", [3, "0×5"])];
    const t = all.map(planText);
    return eq(all.map(p => p.kind), ["new","up","hold","back","heavy","stall","up","hold"]) && t.every(x => x.length === 2 && x.every(y => y && !/undefined|NaN|null|\{/.test(y))) || t;
  },
};

export async function run() {
  return Object.entries(cases).map(([name, fn]) => {
    try { const v = fn(); return {name, pass: v === true, detail: v === true ? "" : JSON.stringify(v)}; }
    catch (e) { return {name, pass: false, detail: String(e)}; }
    finally { setProfile(null, []); }
  });
}
