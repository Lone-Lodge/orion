// The service worker of a packaged page: the newest one when there is a network, and the
// last one when there is not. NAME keeps it apart from other games at the same address.
const files = ['./', 'page.webmanifest', 'icon.png'];
self.addEventListener('install', (e) => e.waitUntil(
  caches.open(NAME).then((kept) => kept.addAll(files)).then(() => self.skipWaiting())));
self.addEventListener('activate', (e) => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', (e) => {
  if (e.request.method !== 'GET' || !e.request.url.startsWith(self.registration.scope)) return;
  e.respondWith(caches.open(NAME).then(async (kept) => {
    try {
      const answer = await fetch(e.request);
      if (answer.ok) e.waitUntil(kept.put(e.request, answer.clone()));
      return answer;
    } catch {
      return await kept.match(e.request, { ignoreSearch: true }) ?? Response.error();
    }
  }));
});
