// Cloud merge rules (cloudMerge): who wins, tombstones, first sync, untrusted server data. Runs under tests/run-node.mjs.
export async function run() {
  const {cloudMerge} = window.ironLevelCloud;
  const out = [];
  const t = (name, fn) => { try { const r = fn(); out.push({name, pass: r === true, detail: r === true ? "" : String(r)}) } catch (e) { out.push({name, pass: false, detail: e.stack || e}) } };
  const prof = {name: "Артём", sex: "m", bw: 80, gym: "G", hidden: [], custom: []};
  const w = (id, date = "2026-11-01", extra = {}) => ({id, date, exercises: [{ex: "bench", sets: [{w: "60", r: "8"}]}], ...extra});
  const rw = (id, ts, o = {}) => ({id, data: o.data || w(id), deleted: !!o.deleted, updated_at: ts});
  const empty = () => ({since: null, dw: {}, del: {}, dp: 0});
  const T1 = "2026-11-10T10:00:00.000000+00:00", T2 = "2026-11-11T10:00:00.000000+00:00";
  const ms = s => Date.parse(s);

  t("first sync on a new phone: server data lands, nothing is pushed back", () => {
    const r = cloudMerge({profile: null, workouts: []}, empty(), {workouts: [rw("a", T1), rw("b", T2)], profile: {data: prof, updated_at: T1}});
    return r.workouts.length === 2 && r.profile.name === "Артём" && !r.pushP && r.up.length === 0 && r.meta.since === T2 || JSON.stringify(r);
  });
  t("first sync with local data and an empty server: all of it goes up", () => {
    const r = cloudMerge({profile: prof, workouts: [w("a"), w("b")]}, empty(), {workouts: [], profile: null});
    return r.pushP && r.up.slice().sort().join() === "a,b" || JSON.stringify(r);
  });
  t("first sync, both sides have data: union, same id keeps the server copy", () => {
    const r = cloudMerge({profile: prof, workouts: [w("a", "2026-01-01"), w("c")]}, empty(), {workouts: [rw("a", T1, {data: w("a", "2026-02-02")}), rw("b", T1)], profile: {data: prof, updated_at: T1}});
    const ids = r.workouts.map(x => x.id).sort().join();
    return ids === "a,b,c" && r.workouts.find(x => x.id === "a").date === "2026-02-02" && r.up.join() === "c" || JSON.stringify(r);
  });
  t("a newer local edit beats the server row and goes up", () => {
    const meta = {...empty(), since: T1, dw: {a: ms(T2) + 1000}};
    const r = cloudMerge({profile: prof, workouts: [w("a", "2026-03-03")]}, meta, {workouts: [rw("a", T2, {data: w("a", "2026-02-02")})], profile: {data: prof, updated_at: T1}});
    return r.workouts[0].date === "2026-03-03" && r.up.join() === "a" || JSON.stringify(r);
  });
  t("an older local edit loses to the server row and the mark is cleared", () => {
    const meta = {...empty(), since: T1, dw: {a: ms(T1)}};
    const r = cloudMerge({profile: prof, workouts: [w("a", "2026-03-03")]}, meta, {workouts: [rw("a", T2, {data: w("a", "2026-02-02")})], profile: {data: prof, updated_at: T2}});
    return r.workouts[0].date === "2026-02-02" && r.up.length === 0 && !("a" in r.meta.dw) || JSON.stringify(r);
  });
  t("a tombstone from the server deletes the workout here", () => {
    const meta = {...empty(), since: T1};
    const r = cloudMerge({profile: prof, workouts: [w("a"), w("b")]}, meta, {workouts: [rw("a", T2, {deleted: true, data: {}})], profile: {data: prof, updated_at: T1}});
    return r.workouts.map(x => x.id).join() === "b" && r.meta.since === T2 || JSON.stringify(r);
  });
  t("a local deletion newer than the server row stays a deletion and is pushed", () => {
    const meta = {...empty(), since: T1, del: {a: ms(T2) + 1}};
    const r = cloudMerge({profile: prof, workouts: []}, meta, {workouts: [rw("a", T2)], profile: {data: prof, updated_at: T1}});
    return r.workouts.length === 0 && r.del.join() === "a" || JSON.stringify(r);
  });
  t("profile: a newer local edit is pushed, an older one is replaced", () => {
    const local = {...prof, bw: 90};
    const a = cloudMerge({profile: local, workouts: []}, {...empty(), since: T1, dp: ms(T2) + 1}, {workouts: [], profile: {data: prof, updated_at: T2}});
    const b = cloudMerge({profile: local, workouts: []}, {...empty(), since: T1, dp: ms(T1)}, {workouts: [], profile: {data: prof, updated_at: T2}});
    return a.pushP && a.profile.bw === 90 && !b.pushP && b.profile.bw === 80 && b.meta.dp === 0 || JSON.stringify([a, b]);
  });
  t("untrusted server rows: bad id, bad date and junk are dropped; the row id wins over the data id", () => {
    const bad = [rw("ok", T1, {data: {...w("zzz")}}), rw("x<y", T1), rw("d", T1, {data: w("d", "not-a-date")}), {id: "n", data: null, deleted: false, updated_at: T1}];
    const r = cloudMerge({profile: prof, workouts: []}, {...empty(), since: T1}, {workouts: bad, profile: {data: prof, updated_at: T1}});
    return r.workouts.map(x => x.id).join() === "ok" || JSON.stringify(r.workouts.map(x => x.id));
  });
  t("an unreadable server profile never replaces a good local one", () => {
    const r = cloudMerge({profile: prof, workouts: []}, {...empty(), since: T1}, {workouts: [], profile: {data: {name: "", bw: 5}, updated_at: T2}});
    return r.profile.name === "Артём" && r.pushP || JSON.stringify(r);
  });
  t("merge does not change its inputs", () => {
    const meta = {...empty(), dw: {a: 5}}, local = {profile: prof, workouts: [w("a")]}, before = JSON.stringify([meta, local]);
    cloudMerge(local, meta, {workouts: [rw("a", T2)], profile: null});
    return JSON.stringify([meta, local]) === before || "inputs were mutated";
  });
  /* the running sync() with a fake server: only pull() and api() are replaced */
  const {cloud, store, S} = window.ironLevelCloud, L = window.localStorage, K = "ironlevel.v1";
  const live = async (name, fn) => {
    const keep = [S.profile, S.workouts, S.demo, S.active, cloud.st, cloud.pull, cloud.api, L.getItem(K), L.getItem(K + ".cloud")], sent = [];
    try {
      cloud.st = {...empty(), auth: {access: "a", refresh: "r", exp: Date.now() + 1e7, uid: "u", email: ""}, last: 0};
      cloud.pull = async () => ({workouts: [], profile: null}); cloud.api = async (m, p, b) => { sent.push(...b); return null };
      S.profile = {...prof}; S.workouts = []; S.demo = false; S.active = {id: "x", exercises: []};   // active: sync() leaves the screen alone
      const r = await fn(sent); out.push({name, pass: r === true, detail: r === true ? "" : String(r)});
    } catch (e) { out.push({name, pass: false, detail: e.stack || e}) }
    clearTimeout(cloud.timer);
    [S.profile, S.workouts, S.demo, S.active, cloud.st, cloud.pull, cloud.api] = keep;
    keep[7] === null ? L.removeItem(K) : L.setItem(K, keep[7]); keep[8] === null ? L.removeItem(K + ".cloud") : L.setItem(K + ".cloud", keep[8]);
  };
  await live("the example log is neither sent nor stored", async sent => {
    S.demo = true; S.workouts = [w("demo1")]; await cloud.sync(); await store.saveProfile(S.profile);
    const kept = JSON.parse(L.getItem(K)).workouts.length;
    return sent.length === 0 && kept === 0 && S.workouts.length === 1 || JSON.stringify([sent, kept]);
  });
  await live("deleted and saved while the pull was running: both survive the merge", async sent => {
    S.workouts = [w("a"), w("b")]; cloud.st.since = T1;
    cloud.pull = async () => { S.workouts = S.workouts.filter(x => x.id !== "a").concat(w("c")); cloud.st.del.a = cloud.st.dw.c = Date.now(); return {workouts: [], profile: null} };
    await cloud.once();
    const ids = S.workouts.map(x => x.id).join();
    return ids === "b,c" && sent.filter(r => r.id).map(r => r.id + r.deleted).join() === "cfalse,atrue" || JSON.stringify([ids, sent]);
  });
  /* sign-in errors in words a stranger understands; deleting the account */
  const answer = (status, body) => { window.fetch = async () => ({ok: status < 400, status, json: async () => body}) };
  await live("an address the mail service refuses gets an explanation, not the server's text", async () => {
    const msg = [];
    for (const [st, code] of [[400, "email_address_not_authorized"], [429, "over_email_send_rate_limit"], [403, "otp_expired"], [400, "email_address_invalid"]]) {
      answer(st, {error_code: code, msg: "server text"}); try { await cloud.sendCode("a@b.c") } catch (e) { msg.push(e.message + e.status) }
    }
    delete window.fetch;
    return new Set(msg).size === 4 && msg.every(m => /[а-я]/.test(m) && !/server/.test(m)) || JSON.stringify(msg);
  });
  await live("delete account: the function in the database, or the rows if it is not there yet; the phone keeps its data", async () => {
    const calls = [], me = cloud.st.auth; S.workouts = [w("a")]; answer(204, null);
    cloud.api = async (m, p) => { calls.push(m + " " + p) }; const a = await cloud.wipe(), out1 = cloud.st.auth;
    cloud.st = {...empty(), auth: me, last: 0};
    cloud.api = async (m, p) => { calls.push(m + " " + p); if (m === "POST") throw Object.assign(new Error("x"), {status: 404}) }; const b = await cloud.wipe();
    cloud.st = {...empty(), auth: me, last: 0}; let kept = false;
    cloud.api = async () => { throw Object.assign(new Error("offline"), {status: 0}) }; try { await cloud.wipe() } catch (e) { kept = !!cloud.st.auth && !cloud.busy }
    delete window.fetch;
    return a === true && b === false && out1 === null && kept && S.workouts.length === 1 && calls.join() === "POST rpc/delete_my_account,POST rpc/delete_my_account,DELETE workouts?user_id=eq.u,DELETE profiles?user_id=eq.u" || JSON.stringify([a, b, kept, calls]);
  });
  await live("the step with the code survives a restart for an hour", async () => {
    cloud.ask.set("a@b.c"); const a = cloud.ask.get();
    L.setItem(K + ".cloud.ask", JSON.stringify({email: "a@b.c", t: Date.now() - 37e5})); const b = cloud.ask.get(); cloud.ask.set(null);
    return a === "a@b.c" && b === null && L.getItem(K + ".cloud.ask") === null || JSON.stringify([a, b]);
  });
  /* group: the numbers next to mine, and rows from the server are not trusted */
  const {trainStats, parseGroup, exFor} = window.ironLevelGroup;
  const of = id => ({bench: {n: "B", g: "chest"}, pull: {n: "P", g: "back", bw: true}}[id]);
  const set = (w, r, n = 1) => Array.from({length: n}, () => ({w: String(w), r: String(r)}));
  await live("group: working sets, days and reps per week; warm-up and old workouts left out", async () => {
    const t = trainStats([{id: "1", date: "2026-12-20", exercises: [{ex: "bench", sets: [...set(40, 10, 2), ...set(80, 8, 3), {w: "80", r: ""}]}]},
      {id: "2", date: "2026-12-10", exercises: [{ex: "bench", sets: set(80, 6, 1)}, {ex: "pull", sets: set(0, 8, 4)}, {ex: "gone", sets: set(1, 1)}]},
      {id: "3", date: "2026-11-01", exercises: [{ex: "bench", sets: set(90, 5, 5)}]}], of, "2026-12-25");
    return t.days === .5 && t.total === 2 && t.sets.chest === 1 && t.sets.back === 1 && t.ex[0].lo === 6 && t.ex[0].hi === 8 && t.ex[0].best.w === 90 && t.last === "2026-12-20" || JSON.stringify(t);
  });
  await live("group: somebody new is measured by the days they have been here", async () => {
    const t = trainStats([{id: "1", date: "2026-12-25", exercises: [{ex: "bench", sets: set(80, 8, 3)}]}, {id: "2", date: "2026-12-12", exercises: [{ex: "bench", sets: set(80, 8, 3)}]}], of, "2026-12-25");
    return t.total === 3 && t.days === 1 && trainStats([], of, "2026-12-25").total === 0 || JSON.stringify(t);
  });
  await live("group: broken or hostile rows are dropped, names cut, own machines kept", async () => {
    const g = parseGroup({name: "G".repeat(99), owner: true, code: "<img>", members: [null, {id: "a b", name: "x"}, {id: "u1", name: 5, custom: "no", workouts: "no"},
      {id: "u2", name: "N".repeat(60), custom: [{id: "c-1", n: "Mine", g: "back"}, {id: "\"><b", n: "x", g: "back"}], workouts: [{id: "w", date: "2026-12-20", exercises: [{ex: "c-1", sets: set(10, 10)}]}, {id: "w2", date: "bad", exercises: []}]}]});
    const [a, b] = g.members;
    return g.members.length === 2 && g.name.length === 40 && g.code === "" && a.name.length > 0 && a.workouts.length === 0 && b.name.length === 24 && b.custom.length === 1 && b.workouts.length === 1 && exFor(b)("c-1").n === "Mine" && parseGroup(null) === null || JSON.stringify(g);
  });
  return out;
}
