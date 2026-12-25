const C='air1-v139';const SHELL=['./','index.html','data.js','mapdata.js','notes.js','extra.js','tpl.js','need.js','con.js','formulas.js','ratta.js','subc.js','katex/katex.min.js','katex/katex.min.css','manifest.json','icon-192.png','icon-512.png','apple-touch-icon.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(SHELL)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{if(e.request.method!=='GET')return;const u=new URL(e.request.url);
  if(u.origin===location.origin&&/\/(index\.html|data\.js|mapdata\.js|notes\.js|extra\.js|tpl\.js|need\.js|con\.js|formulas\.js|ratta\.js|subc\.js)?$/.test(u.pathname)){e.respondWith(fetch(e.request).then(r=>{const cl=r.clone();caches.open(C).then(c=>c.put(e.request,cl));return r}).catch(()=>caches.match(e.request)));return}
  e.respondWith(caches.match(e.request).then(r=>r||fetch(e.request).then(res=>{if(res.ok&&u.origin===location.origin){const cl=res.clone();caches.open(C).then(c=>c.put(e.request,cl))}return res})))});
