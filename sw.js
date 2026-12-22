// Offline: arquivos do app = rede primeiro; bibliotecas e modelos com versão fixa no endereço = cache primeiro.
const CACHE='cervical-v1',LOCAL=['./','manifest.webmanifest','head.glb','icon-192.png'];
const T='https://cdn.jsdelivr.net/npm/three@0.160.0/',THREE=[T+'build/three.module.js',T+'examples/jsm/loaders/GLTFLoader.js',T+'examples/jsm/utils/BufferGeometryUtils.js'];
const PINNED=['cdn.jsdelivr.net','storage.googleapis.com'];
self.addEventListener('install',e=>e.waitUntil(caches.open(CACHE).then(c=>c.addAll(LOCAL).then(()=>c.addAll(THREE).catch(()=>{}))).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('cervical-')&&x!==CACHE).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{
 const r=e.request,u=new URL(r.url);if(r.method!=='GET')return;
 const pinned=PINNED.includes(u.hostname);if(!pinned&&u.origin!==location.origin)return;
 e.respondWith((async()=>{
  const c=await caches.open(CACHE),hit=await c.match(r);if(pinned&&hit)return hit;
  try{const res=await fetch(r);if(res.ok)e.waitUntil(c.put(r,res.clone()).catch(()=>{}));return res}
  catch(err){if(hit)return hit;if(r.mode==='navigate'){const home=await c.match('./');if(home)return home}throw err}
 })());
});
