// The page works offline once it has been visited, and so can be installed.
//
// Three things are kept: the page, its words.js, and its web fonts.  The page is asked of the network first, so that a new
// version shows at once, and the copy is for when there's no answer in a few seconds.  The others never change at their
// address.  With a new page its own words are stored first, so the two that are kept always belong together.

const CACHE = "aavizoon-v1", PAGE = new URL("./", location).href, WORDS = PAGE + "words.js?v=";
const FONTS = /^https:\/\/fonts\.(googleapis|gstatic)\.com\//;
const store = caches.open(CACHE);

// Only the page itself: a Wi-Fi's login page answers for every address with its own.
const genuine = res => res.ok && res.type === "basic" && !res.redirected;

async function keep(res) {
  if (!genuine(res)) throw new Error("not the page");
  const cache = await store, html = await res.text(), words = new URL(html.match(/words\.js\?v=\w+/)[0], PAGE).href;
  if (!await cache.match(words)) {
    const file = await fetch(words);
    if (!genuine(file)) throw new Error("not the words");
    await cache.put(words, file);
  }
  await cache.put(PAGE, new Response(html, { headers: { "Content-Type": "text/html; charset=utf-8" } }));
  for (const { url } of await cache.keys()) if (url.startsWith(WORDS) && url !== words) await cache.delete(url);
  await keepFonts(cache, html).catch(() => {});       // without them it's other fonts, but it works
}

async function keepFonts(cache, html) {
  const address = html.match(/https:\/\/fonts\.googleapis\.com\/css2[^"]+/)[0].replaceAll("&amp;", "&");
  if (await cache.match(address, { ignoreVary: true })) return;
  const css = await fetch(address), text = await css.clone().text();
  await cache.addAll([...text.matchAll(/\/\* (?:latin|arabic) \*\/[^}]*?url\((.+?)\)/g)].map(found => found[1]));
  await cache.put(address, css);                      // last, as it says that the files are here
}

async function page(net) {
  const copy = await (await store).match(PAGE);
  if (!copy) return net;
  return Promise.race([net.then(res => genuine(res) ? res : copy, () => copy), new Promise(done => setTimeout(done, 3000, copy))]);
}

async function file(request) {
  const cache = await store, { url } = request;
  return await cache.match(url, { ignoreVary: true }) || fetch(request).catch(async () => await cache.match(url, { ignoreSearch: url.startsWith(WORDS) }) || Response.error());
}

addEventListener("install", event => event.waitUntil(fetch(PAGE, { cache: "no-cache" }).then(keep).then(() => skipWaiting())));

// Only Aavizoon's own old caches: behdad.org's other apps have theirs in the same place.
addEventListener("activate", event => event.waitUntil(caches.keys()
  .then(names => Promise.all(names.filter(name => name.startsWith("aavizoon-") && name !== CACHE).map(name => caches.delete(name))))
  .then(() => clients.claim())));

addEventListener("fetch", event => {
  const { request } = event, { url } = request, bare = url.replace(/[?#].*/, "");
  if (request.method !== "GET") return;
  if (request.mode === "navigate") {
    if (bare !== PAGE && bare !== PAGE + "index.html") return;
    const net = fetch(request, { cache: "no-cache" });
    event.waitUntil(net.then(res => keep(res.clone())).catch(() => {}));
    event.respondWith(page(net));
  } else if (url.startsWith(WORDS) || FONTS.test(url)) event.respondWith(file(request));
});
