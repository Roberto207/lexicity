// Service worker: guarda o app e os dados para funcionar sem rede.
// Rede primeiro, para frases corrigidas chegarem no deploy seguinte; o cache só vale quando ela falha.
const CACHE = "lexicity-v4";
const ARQUIVOS = ["./", "index.html", "app.js", "estudo.js", "cidade.js", "cenarios.js", "cenarios.json", "estilo.css", "manifest.webmanifest", "icone.svg", "icone-192.png",
  "data/lugares.json", "data/dicionario.json", "data/gramatica.json"];

/** Guarda o app e toda arte citada em cenarios.json, para os cenários abrirem sem rede. */
async function guardarTudo() {
  const cenas = Object.values(await (await fetch("cenarios.json")).json()).flat();
  const artes = new Set(cenas.flatMap((c) => [c.fundo, ...c.objetos.map((o) => o.arte)]));
  await (await caches.open(CACHE)).addAll([...ARQUIVOS, ...[...artes].map((a) => `arte/${a}.svg`)]);
  await self.skipWaiting();
}

self.addEventListener("install", (e) => { e.waitUntil(guardarTudo()); });

self.addEventListener("activate", (e) => { e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim())); });

self.addEventListener("fetch", (e) => {
  if (e.request.method !== "GET" || !e.request.url.startsWith(self.location.origin)) return;
  if (new URL(e.request.url).pathname.startsWith("/api/")) return; // progresso nunca vai para o cache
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
