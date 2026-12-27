/* 코스 플랜 — 인터넷이 있으면 항상 새 파일을 받고, 없을 때만 저장해 둔 화면을 엶.
   플랜 데이터는 Firestore가 따로 보관하므로 여기서는 다루지 않음 */
const C='cosshare-3',SHELL=['./','config.js?v=4','calendar-data.json','studios.json','icon-192.png?v=1','favicon.svg?v=1'];
const LIB=/^https:\/\/(www\.gstatic\.com\/firebasejs|fonts\.googleapis\.com|fonts\.gstatic\.com)\//;
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(C).then(c=>Promise.all(SHELL.map(u=>fetch(u,{cache:'no-cache'}).then(r=>r.ok&&c.put(u,r)).catch(()=>{})))))});
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(K=>Promise.all(K.filter(k=>k.startsWith('cosshare-')&&k!==C).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{const q=e.request;if(q.method!=='GET')return;const u=new URL(q.url);
 if(LIB.test(q.url)){e.respondWith((async()=>{const c=await caches.open(C),h=await c.match(q.url);if(h)return h;try{const r=await fetch(q.url,{mode:'cors',credentials:'omit'});if(r.ok)await c.put(q.url,r.clone());return r}catch{return fetch(q)}})());return}
 if(u.origin!==location.origin||!u.pathname.startsWith(new URL(registration.scope).pathname))return;
 if(u.pathname.endsWith('/version.json')){e.respondWith(fetch(q,{cache:'no-store'}));return}
 const nav=q.mode==='navigate',home=u.pathname===new URL(registration.scope).pathname||u.pathname.endsWith('/index.html'),key=nav&&home?'./':q;
 e.respondWith((async()=>{const c=await caches.open(C);try{const r=await fetch(nav?q.url:q,{cache:'no-cache',credentials:'same-origin'});if(r.ok)e.waitUntil(c.put(key,r.clone()));return r}catch(er){const h=await c.match(key);if(h)return h;throw er}})())});
