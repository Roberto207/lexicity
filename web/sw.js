// Service worker: guarda o app e os dados para funcionar sem rede.
// Rede primeiro, para frases corrigidas chegarem no deploy seguinte; o cache só vale quando ela falha.
const CACHE = "lexicity-v2";
const ARQUIVOS = ["./", "index.html", "app.js", "cidade.js", "estilo.css", "manifest.webmanifest", "icone.svg", "icone-192.png",
  "data/lugares.json", "data/dicionario.json", "data/gramatica.json"];

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(ARQUIVOS)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (e) => { e.waitUntil(self.clients.claim()); });

self.addEventListener("fetch", (e) => {
  if (e.request.method !== "GET" || !e.request.url.startsWith(self.location.origin)) return;
  e.respondWith((async () => {
    const cache = await caches.open(CACHE);
    try {
      const resposta = await fetch(e.request);
      if (resposta.ok) cache.put(e.request, resposta.clone());
      return resposta;
    } catch (erro) {
      const guardada = await cache.match(e.request, { ignoreSearch: true });
      if (guardada) return guardada;
      throw erro;
    }
  })());
});
