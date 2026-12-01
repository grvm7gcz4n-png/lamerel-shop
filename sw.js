// LamereL: сначала сеть (свежие цены и остатки), кэш только если нет интернета
const C='lamerel-v2';
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(C).then(c=>c.addAll(['/','/logo.png','/icons/icon-192.png'])).catch(()=>{}))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
  const r=e.request; if(r.method!=='GET'||new URL(r.url).origin!==location.origin)return;
  // страницы, скрипты и данные всегда сверяем с сервером, чтобы правки сразу были видны и на компьютере, и в телефоне
  const fresh=r.mode==='navigate'||/\.(html|js|json)$/.test(new URL(r.url).pathname)||new URL(r.url).pathname.endsWith('/');
  e.respondWith(fetch(r,fresh?{cache:'no-cache'}:undefined).then(res=>{if(res.ok){const cp=res.clone();caches.open(C).then(c=>c.put(r,cp))}return res})
    .catch(()=>caches.match(r).then(m=>m||caches.match('/'))));
});
