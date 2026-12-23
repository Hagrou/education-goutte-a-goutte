const CACHE="gag-fe42eaf8c3fc";
const FILES=["./","index.html","en/index.html","manifest.webmanifest","icon.svg","icon-192.png","icon-512.png","apple-touch-icon.png"];
self.addEventListener("install",e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES)).then(()=>self.skipWaiting()))});
self.addEventListener("activate",e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener("fetch",e=>{const r=e.request;if(r.method!=="GET"||new URL(r.url).origin!==location.origin)return;
  if(r.mode==="navigate"){const u=new URL(r.url),key=u.pathname.endsWith("/")?u.pathname+"index.html":u.pathname;
    e.respondWith(fetch(r).then(res=>{const c=res.clone();if(res.ok)caches.open(CACHE).then(k=>k.put(key,c));return res}).catch(()=>caches.match(key).then(m=>m||caches.match("index.html"))));return}
  e.respondWith(caches.match(r,{ignoreSearch:true}).then(m=>m||fetch(r)))});
