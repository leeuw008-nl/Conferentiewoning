/* Conferentiewoning PWA - NOOIT een oude pagina serveren: bij elke upload naar GitHub moet de nieuwe versie meteen zichtbaar zijn. */
const CACHE='conferentiewoning-v1';
self.addEventListener('install',e=>{self.skipWaiting();});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.map(k=>caches.delete(k)))).then(()=>self.clients.claim()));});
self.addEventListener('fetch',e=>{
  if(e.request.method!=='GET')return;
  e.respondWith(fetch(e.request).then(resp=>{
    const kopie=resp.clone();
    caches.open(CACHE).then(c=>c.put(e.request,kopie)).catch(()=>{});
    return resp;
  }).catch(()=>caches.match(e.request).then(hit=>hit||caches.match('./index.html'))));
});
