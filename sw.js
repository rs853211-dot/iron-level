/* Iron Level service worker: the app opens without a network.
   Strategy: answer from the cache at once, refresh the cache from the network in the background, so a new version
   shows up on the next launch. Nothing to bump per release. Only same-origin GET requests are handled.
   Data lives in localStorage and never passes through here. */
const CACHE = "ironlevel-shell-1";
const SHELL = ["./", "index.html", "manifest.webmanifest", "icons/icon-180.png", "icons/icon-192.png", "icons/icon-512.png", "icons/icon-maskable-512.png",
  "fonts/inter-cyrillic.woff2", "fonts/inter-latin.woff2"];
/* pictures of the machines: GEAR has a top view (map) and a side view (cards, lists), SMALL only a side view */
const GEAR = ("m-chest m-fly m-shp m-row hs-bench legpress mach m-lat m-back m-legp m-ext m-scurl m-pcurl m-bic m-bicd m-tri m-tpress m-abd m-glute m-had m-habd m-torso hs-incl hs-super hs-decl hs-shp hs-wpull hs-flat hs-hrow hs-row hs-lrow hs-legp hack hs-vsquat hs-gdrive m-calf hs-ab lever bench incl decl legr hyper rack smith smith-v platform dbrack cable cab-lat cab-row chin rig turf bag tread ellip stair bike recumb row").split(" ");
const SMALL = ("i-dumbbell i-barbell i-ezbar i-plate i-kettlebell i-slamball i-trx i-pullup i-dip i-rope i-vbar i-curlbar").split(" ");
/* the character: per person and side four builds (first digit) with four strength levels each, the map of muscle groups and the way from picture to picture */
const BODY = ["m-front", "m-back", "f-front", "f-back"].flatMap(k => ["map", "shift", ...[0, 1, 2, 3].flatMap(b => [0, 1, 2, 3].map(i => `${b}${i}`))].map(n => `body/${k}-${n}.webp`));
const PICS = GEAR.map(n => `gear/top/${n}.webp`).concat(GEAR.concat(SMALL).map(n => `gear/side/${n}.webp`), BODY);

/* files of an older version that nothing asks for any more. Called when the app starts: the page that opens is the new one */
const tidy = async () => {
  const keep = new Set([...SHELL, ...PICS].map(p => new URL(p, self.registration.scope).href)), cache = await caches.open(CACHE);
  for (const r of await cache.keys()) if (!keep.has(r.url.split(/[?#]/)[0])) await cache.delete(r);
};

self.addEventListener("install", e => {
  /* the app must be complete; a picture that fails to load now is fetched on first use instead */
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL).then(() => Promise.all(PICS.map(p => c.add(p).catch(() => {})))))
    .then(() => self.skipWaiting()));
});
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k.startsWith("ironlevel-") && k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});
self.addEventListener("fetch", e => {
  const req = e.request, url = new URL(req.url);
  if (req.method !== "GET" || url.origin !== self.location.origin) return;
  if (req.mode === "navigate") e.waitUntil(tidy().catch(() => {}));
  e.respondWith((async () => {
    const cache = await caches.open(CACHE);
    const hit = await cache.match(req, {ignoreSearch: req.mode === "navigate"});
    const fresh = fetch(req).then(res => { if (res.ok && res.type === "basic") cache.put(req, res.clone()); return res }).catch(() => null);
    if (hit) { e.waitUntil(fresh); return hit }
    const res = await fresh;
    if (res) return res;
    if (req.mode === "navigate") { const shell = await cache.match("index.html"); if (shell) return shell }
    return Response.error();
  })());
});
