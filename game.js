'use strict';
const $=id=>document.getElementById(id), cv=$('world'), g=cv.getContext('2d'), keys=new Set(), touch=new Set();
let world, atlasImg, borderImg, showBorders=true, state=null, camera={x:470,y:430}, visual=null, joined=false, busy=false, registering=false, zoom=1.65, started=performance.now(), mapOpen=false, dest=null, mapView={s:1,x:0,y:0}, lastFrame=0, toastTimer, retries=0;const chunks=new Map(), pending=new Map();let ready=false;let clockOffset=Date.now()-performance.now();
function toast(s){$('toast').textContent=s;$('toast').hidden=false;clearTimeout(toastTimer);toastTimer=setTimeout(()=>$('toast').hidden=true,3200)}
async function get(path){let r=await fetch(path);if(!r.ok)throw Error('World request failed ('+r.status+')');return r.json()}
async function post(path,d={}){let r=await fetch('/api/'+path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)});let j=await r.json();if(!r.ok)throw Object.assign(new Error(j.error||'Request failed'),{status:r.status});return j}
function loadImage(src){return new Promise((resolve,reject)=>{let i=new Image();i.onload=()=>resolve(i);i.onerror=()=>reject(Error('Atlas image unavailable'));i.src=src})}
function loadChunk(cx,cy){if(cx<0||cy<0||cx>=world.width/64||cy>=world.height/64)return Promise.resolve();let k=cx+','+cy;if(chunks.has(k)){const recent=chunks.get(k);chunks.delete(k);chunks.set(k,recent);return Promise.resolve();}if(pending.has(k))return pending.get(k);let promise=get('/api/chunk?x='+cx+'&y='+cy).then(j=>{if(state && j.revision<state.revision)return;let decode=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));chunks.set(k,{t:decode(j.t),p:decode(j.p),objects:j.objects});if(chunks.size>128)chunks.delete(chunks.keys().next().value)}).catch(e=>{if(joined)toast('Terrain connection interrupted; retrying.');throw e}).finally(()=>pending.delete(k));pending.set(k,promise);return promise}
function cell(x,y){if(x<0||y<0||x>=world.width||y>=world.height)return [9,0];let c=chunks.get((x>>6)+','+(y>>6));if(!c)return null;let i=(y&63)*64+(x&63);return [c.t[i],c.p[i]]}
function preload(x,y,r=1){let a=[],cx=Math.floor(x/64),cy=Math.floor(y/64);for(let j=-r;j<=r;j++)for(let i=-r;i<=r;i++)a.push(loadChunk(cx+i,cy+j));return Promise.all(a)}
function resize(){if(joined)$('touch').hidden=!(matchMedia('(pointer:coarse), (max-width:700px)').matches || navigator.maxTouchPoints>0);cv.width=Math.ceil(innerWidth/zoom);cv.height=Math.ceil(innerHeight/zoom);g.imageSmoothingEnabled=false;if(mapOpen)fitMap()}
addEventListener('resize',resize);resize();
function scene(now){
 requestAnimationFrame(scene);
 if(!ready || !atlasImg)return;
 const dt=Math.min(.06,(now-lastFrame)/1000||.016);lastFrame=now;
 if(!joined){const v=world.places[world.benchmark];camera.x=v.x+2+Math.sin((now-started)/17000)*2;camera.y=v.y+.5;}
 else if(state){
   const p=state.me;
   if(!visual||Math.hypot(p.x-visual.x,p.y-visual.y)>20){visual={x:p.x,y:p.y};camera={...visual};}
   const a=1-Math.exp(-dt*19);
   visual.x+=(p.x-visual.x)*a;visual.y+=(p.y-visual.y)*a;camera.x+=(visual.x-camera.x)*a;camera.y+=(visual.y-camera.y)*a;
 }
 Scene.render(now);drawWaypoint();
}
requestAnimationFrame(scene);
function localName(p,fallback){let best=null,range=6;for(const lm of world.landmarks){const d=Math.hypot(lm.x-p.x,lm.y-p.y);if(d<range){range=d;best=lm.name}}return best||fallback}
function accept(s,instant=false){if(state&&s.revision<state.revision)return;if(state&&s.revision!==state.revision){chunks.clear();preload(s.me.x,s.me.y).catch(e=>toast(e.message));}state=s;loadWaypoint(s.me.name);$('gallery').hidden=!s.gallery;$('gallery').textContent=s.gallery||'';$('clearTimber').hidden=!s.timber;$('dress').title=s.me.appearance==='cloak'?'Wear wayfarer outfit':'Wear shield bearer outfit';clockOffset=s.serverTime*1000-performance.now();let p=s.me,r=world.realms[Math.floor(s.province/4)],pr=world.provinces[s.province];$('realmName').textContent=r.name.toUpperCase();$('provinceName').textContent=Scene.interior(p.x,p.y)?.name||(s.stop!=null?world.places[s.stop].name:localName(p,pr.name));$('coordinates').textContent=Math.floor(p.x)+' / '+Math.floor(p.y);$('citizenName').textContent=p.name;$('online').textContent=s.online+' explorer'+(s.online!==1?'s':'')+' online';if(instant||!visual){camera={x:p.x,y:p.y};visual={...camera}}$('teleport').hidden=!s.inspector;drawMini();if(mapOpen)drawMap();updatePassage()}
function progress(done,total,text){
 const pct=Math.round(100*done/total);$('loadStatus').textContent=text;
 $('loadProgress').style.width=pct+'%';$('loadProgress').parentNode.setAttribute('aria-valuenow',String(pct));
}
async function arrival(x,y){
 const list=[];for(let j=(y>>6)-1;j<=(y>>6)+1;j++)for(let i=(x>>6)-1;i<=(x>>6)+1;i++)list.push([i,j]);
 let done=0;progress(0,list.length,'Opening nearby roads…');
 await Promise.all(list.map(async ([i,j])=>{await loadChunk(i,j);progress(++done,list.length,'Preparing arrival · '+done+' / '+list.length+' districts');}));
}
async function enter(s){$('loading').hidden=false;$('login').hidden=true;await arrival(s.me.x,s.me.y);joined=true;accept(s,true);$('hud').hidden=false;$('touch').hidden=!(matchMedia('(pointer:coarse), (max-width:700px)').matches||navigator.maxTouchPoints>0);$('loading').hidden=true;keys.clear()}
function authMode(create){registering=create;$('signTab').classList.toggle('selected',!create);$('createTab').classList.toggle('selected',create);$('realmField').hidden=!create;$('authTitle').textContent=create?'Create a character':'Welcome back';$('authDesc').textContent=create?'Choose your name and starting kingdom.':'Return to your character.';$('submit').textContent=create?'Enter the world':'Enter the world';$('password').autocomplete=create?'new-password':'current-password';$('authError').textContent=''}
$('signTab').onclick=()=>authMode(false);$('createTab').onclick=()=>authMode(true);$('realmChoice').onchange=()=>{$('realmValue').textContent=(+$('realmChoice').value===0?'Arrive at Alder Vale’s market green.':world.realms[+$('realmChoice').value].tradition+' · Arrive in the capital.');started=performance.now()-20_000*(+$('realmChoice').value)};
$('auth').onsubmit=async e=>{e.preventDefault();if(busy||!ready)return;busy=true;$('submit').disabled=true;$('authError').textContent='';try{let s=await post(registering?'register':'login',{username:$('username').value.trim(),password:$('password').value,realm:+$('realmChoice').value,village:true});$('password').value='';await enter(s)}catch(e){$('loading').hidden=true;$('login').hidden=false;$('authError').textContent=e.message}finally{busy=false;$('submit').disabled=false}};
function exit(msg){waypoint=null;wayUser=null;joined=false;state=null;visual=null;mapOpen=false;dest=null;$('teleport').disabled=true;$('passage').close();$('touch').hidden=true;$('atlasPanel').hidden=true;$('hud').hidden=true;$('login').hidden=false;$('loading').hidden=true;$('authError').textContent=msg||'';keys.clear();touch.clear()}
$('logout').onclick=async()=>{if(operation)return;operation=true;try{await post('logout');exit('Signed out.')}catch(e){toast(e.message)}finally{operation=false}};
function direction(){let a=k=>keys.has(k)||touch.has(k);return [Number(a('d')||a('arrowright'))-Number(a('a')||a('arrowleft')),Number(a('s')||a('arrowdown'))-Number(a('w')||a('arrowup'))]}
setInterval(async()=>{if(!joined||busy||operation)return;busy=true;try{let [dx,dy]=mapOpen||$('passage').open||state?.journey?[0,0]:direction();const next=await post('tick',{dx,dy,paused:mapOpen||$('passage').open,run:keys.has('shift')});if(!operation&&joined)accept(next);retries=0}catch(e){if(e.status===401)exit(e.message);else if(++retries===3)toast('Connection interrupted. Reconnecting…')}finally{busy=false}},100);
function drawMini(){if(!atlasImg||!state)return;const c=$('mini'),m=c.getContext('2d'),p=state.me;
 const span=186,high=span*c.height/c.width;const x=Math.max(0,Math.min(world.width-span,p.x-span/2)),y=Math.max(0,Math.min(world.height-high,p.y-high/2));
 m.drawImage(atlasImg,x/2,y/2,span/2,high/2,0,0,c.width,c.height);const px=(p.x-x)*c.width/span,py=(p.y-y)*c.height/high;
 m.beginPath();m.arc(px,py,4,0,Math.PI*2);m.fillStyle='#872f1d';m.fill();m.strokeStyle='#fff5dd';m.lineWidth=2;m.stroke();}
let showRoutes=false;
$('atlasRoutes').onclick=()=>{showRoutes=!showRoutes;$('atlasRoutes').setAttribute('aria-pressed',String(showRoutes));drawMap();};
$('dress').onclick=async()=>{if(operation)return;operation=true;try{accept(await post('dress',{appearance:state.me.appearance==='cloak'?'linen':'cloak'}));toast(state.me.appearance==='cloak'?'Shield bearer outfit equipped':'Wayfarer outfit equipped');}catch(e){toast(e.message)}finally{operation=false}};
$('clearTimber').onclick=async()=>{if(operation||!state.timber)return;operation=true;try{accept(await post('clear-timber',{feature:state.timber}));toast('Fallen timber cleared');}catch(e){toast(e.message)}finally{operation=false}};
function fitMap(){let c=$('atlas'),b=c.getBoundingClientRect();c.width=Math.max(1,b.width|0);c.height=Math.max(1,b.height|0);mapView.s=Math.min((c.width-12)/world.width,(c.height-12)/world.height);mapView.x=(c.width-world.width*mapView.s)/2;mapView.y=(c.height-world.height*mapView.s)/2;drawMap()}
function drawMap(){if(!mapOpen||!atlasImg)return;let c=$('atlas'),m=c.getContext('2d'),{s,x,y}=mapView;m.clearRect(0,0,c.width,c.height);m.fillStyle='#d7c39b';m.fillRect(0,0,c.width,c.height);m.drawImage(atlasImg,x,y,world.width*s,world.height*s);if(showBorders&&borderImg)m.drawImage(borderImg,x,y,world.width*s,world.height*s);let pt=(a,b)=>[x+a*s,y+b*s];if(showRoutes){
 m.save();for(const route of world.services){const a=world.places[route.a],b=world.places[route.b],pa=pt(a.x,a.y),pb=pt(b.x,b.y);m.lineWidth=route.kind==='ferry'?2.6:1.25;m.strokeStyle=route.kind==='ferry'?'#104c63':'#673f22';m.setLineDash(route.kind==='ferry'?[3,3]:[5,4]);m.beginPath();m.moveTo(...pa);m.lineTo(...pb);m.stroke();}m.restore();}
 if(s>.48){m.save();m.font='italic 11px Georgia';m.textAlign='left';for(const lm of world.landmarks){const [a,b]=pt(lm.x,lm.y);m.lineWidth=2.5;m.strokeStyle='#efe9d0';m.strokeText(lm.name,a+3,b-3);m.fillStyle='#294b42';m.fillText(lm.name,a+3,b-3);}m.restore();}
 for(let r of world.realms){let [a,b]=pt(r.x,r.y);m.fillStyle=r.color;m.strokeStyle='#fffae8';m.lineWidth=1.6;m.beginPath();m.arc(a,b,5,0,Math.PI*2);m.fill();m.stroke();m.font='bold 12px Georgia';m.textAlign='center';m.strokeStyle='#eff1e2';m.lineWidth=3.4;m.strokeText(r.name,a,b-11);m.fillStyle='#352618';m.fillText(r.name,a,b-11)}if(s>.58){for(let p of world.places){if(p.kind==='capital')continue;let [a,b]=pt(p.x,p.y);m.fillStyle='#ece8d2';m.fillRect(a-2,b-2,4,4);m.font='10px system-ui';m.textAlign='center';m.strokeStyle='#eaf0dc';m.lineWidth=3;m.strokeText(p.name,a,b+12);m.fillStyle='#334a38';m.fillText(p.name,a,b+12)}}if(state){let [a,b]=pt(state.me.x,state.me.y);m.beginPath();m.arc(a,b,6,0,Math.PI*2);m.strokeStyle='#fff';m.lineWidth=3;m.stroke();m.fillStyle='#1c503a';m.fill()}if(dest){let [a,b]=pt(dest.x,dest.y);m.strokeStyle='#f7f4d0';m.lineWidth=4;m.beginPath();m.arc(a,b,9,0,Math.PI*2);m.stroke();m.strokeStyle='#a15b2d';m.lineWidth=2;m.beginPath();m.arc(a,b,9,0,Math.PI*2);m.stroke();m.beginPath();m.moveTo(a-13,b);m.lineTo(a+13,b);m.moveTo(a,b-13);m.lineTo(a,b+13);m.stroke()}}
function openMap(){if(!joined)return;$('passage').close();mapOpen=true;keys.clear();touch.clear();$('atlasPanel').hidden=false;$('mapError').textContent='';requestAnimationFrame(()=>{fitMap();$('atlasClose').focus()})}
function closeMap(){if(mapOpen)$('miniOpen').focus();mapOpen=false;$('atlasPanel').hidden=true;keys.clear()}
function scaleMap(f,px,py){let c=$('atlas'),min=Math.min((c.width-12)/world.width,(c.height-12)/world.height),old=mapView.s,s=Math.max(min*.8,Math.min(8,old*f));px=px??c.width/2;py=py??c.height/2;mapView.x=px-(px-mapView.x)*s/old;mapView.y=py-(py-mapView.y)*s/old;mapView.s=s;drawMap()}
async function selectDest(x,y,name){if(x<0||y<0||x>=world.width||y>=world.height)return;dest={x:Math.floor(x)+.5,y:Math.floor(y)+.5};let d=dest;$('waySet').disabled=false;$('destName').textContent=name||'Survey point';$('destCoords').textContent=Math.floor(x)+' / '+Math.floor(y)+' · checking terrain';$('teleport').disabled=true;$('mapError').textContent='';drawMap();try{await preload(d.x,d.y,0);if(dest!==d)return;let c=cell(d.x|0,d.y|0);if(!c)throw Error('Terrain unavailable; select again.');let [t,p]=c;let pr=world.provinces[p];$('destName').textContent=name||pr.name;$('destCoords').textContent=Math.floor(x)+' / '+Math.floor(y)+' · '+world.realms[pr.realm].name;$('culture').textContent=world.realms[pr.realm].description;let valid=await get('/api/land?x='+Math.floor(d.x)+'&y='+Math.floor(d.y));if(dest!==d)return;if(!valid.passable)$('mapError').textContent='Impassable terrain. Choose land.';else $('teleport').disabled=!state?.inspector}catch(e){$('mapError').textContent=e.message}}
$('miniOpen').onclick=openMap;$('atlasClose').onclick=closeMap;$('atlasPlus').onclick=()=>scaleMap(1.5);$('atlasMinus').onclick=()=>scaleMap(1/1.5);$('atlasReset').onclick=fitMap;$('teleport').onclick=async()=>{if(!dest||!state?.inspector||operation)return;operation=true;$('teleport').disabled=true;try{let s=await post('teleport',dest);await preload(s.me.x,s.me.y);accept(s,true);closeMap();toast('Arrived in '+world.provinces[s.province].name)}catch(e){$('mapError').textContent=e.message;$('teleport').disabled=false}finally{operation=false}};
let drag=null;const ac=$('atlas');ac.onpointerdown=e=>{ac.setPointerCapture(e.pointerId);drag={sx:e.offsetX,sy:e.offsetY,x:mapView.x,y:mapView.y,m:false}};ac.onpointermove=e=>{if(!drag)return;let dx=e.offsetX-drag.sx,dy=e.offsetY-drag.sy;if(Math.hypot(dx,dy)>4)drag.m=true;if(drag.m){mapView.x=drag.x+dx;mapView.y=drag.y+dy;drawMap()}};ac.onpointerup=e=>{if(drag&&!drag.m)selectDest((e.offsetX-mapView.x)/mapView.s,(e.offsetY-mapView.y)/mapView.s);drag=null};ac.onpointercancel=()=>drag=null;ac.addEventListener('wheel',e=>{e.preventDefault();scaleMap(e.deltaY<0?1.2:1/1.2,e.offsetX,e.offsetY)},{passive:false});
$('zoomIn').onclick=()=>{zoom=Math.min(3.8,zoom+.3);resize()};$('zoomOut').onclick=()=>{zoom=Math.max(.95,zoom-.3);resize()};addEventListener('keydown',e=>{if(!joined||/INPUT|SELECT|TEXTAREA/.test(e.target.tagName))return;let k=e.key.toLowerCase();if(['w','a','s','d','arrowup','arrowdown','arrowleft','arrowright','m','escape'].includes(k))e.preventDefault();if(k==='t'&&!e.repeat){e.preventDefault();if(!mapOpen){$('passage').open?$('passage').close():openPassage()}return}if($('passage').open)return;if(k==='m'&&!e.repeat){mapOpen?closeMap():openMap();return}if(k==='escape'){closeMap();return}if(!mapOpen)keys.add(k)});addEventListener('keyup',e=>keys.delete(e.key.toLowerCase()));addEventListener('blur',()=>{keys.clear();touch.clear()});document.querySelectorAll('[data-dir]').forEach(b=>{b.onpointerdown=e=>{b.setPointerCapture(e.pointerId);touch.add(b.dataset.dir)};b.onpointerup=b.onpointercancel=()=>touch.delete(b.dataset.dir)});
(async()=>{try{let done=0;const unit=s=>progress(++done,6,s);
 progress(0,6,'Unsealing the continental atlas…');world=await get('/api/world');unit('Reading the registered artwork…');
 await Vault.load();unit('Matching the terrain swatches…');Scene.prepare();unit('Opening the maps…');
 [atlasImg,borderImg]=await Promise.all([loadImage('atlas.png'),loadImage('borders.png')].map(p=>p.then(im=>{unit('Surveying the arrival district…');return im})));for(let r of world.realms){let o=document.createElement('option');o.value=r.id;o.textContent=r.name+(r.id===0?' · Alder Vale':' · capital');$('realmChoice').append(o);let b=document.createElement('button');b.className='realmLink';let sw=document.createElement('i');sw.className='swatch';sw.style.background=r.color;let n=document.createElement('span');n.textContent=r.name;let v=document.createElement('small');v.textContent='Capital';b.append(sw,n,v);b.onclick=()=>{let c=$('atlas');mapView.x=c.width/2-r.x*mapView.s;mapView.y=c.height/2-r.y*mapView.s;selectDest(r.x,r.y,r.name);drawMap()};$('realmList').append(b)}$('realmValue').textContent='Arrive at Alder Vale’s market green.';$('mapSize').textContent=world.width.toLocaleString()+' × '+world.height.toLocaleString()+' tiles';for(const p of [...world.places,...world.landmarks]){const o=document.createElement('option');o.textContent=p.name;o.value=[p.x,p.y].join(',');$('mapPlace').append(o)}camera={x:world.places[world.benchmark].x,y:world.places[world.benchmark].y};await preload(camera.x,camera.y);ready=true;started=performance.now();unit('World ready');try{let s=await post('session');await enter(s)}catch(e){if(e.status!==401)throw e;$('loading').hidden=true;$('login').hidden=false}}catch(e){$('loadStatus').textContent='Unable to load the world: '+e.message;let b=document.createElement('button');b.textContent='Retry';b.onclick=()=>location.reload();$('loading').append(b)}})();

let operation=false,passageKey='';
$('mapPlace').onchange=e=>{if(!e.target.value)return;const [x,y]=e.target.value.split(',').map(Number);selectDest(x,y,e.target.selectedOptions[0].textContent);};
function openPassage(){keys.clear();touch.clear();$('travelError').textContent='';passageKey='';$('passage').showModal();updatePassage();}
$('travelOpen').onclick=openPassage;$('travelClose').onclick=()=>$('passage').close();
function updatePassage(){
 if(!state||!$('passage').open)return;
 const stop=state.stop==null?null:world.places[state.stop],trip=state.journey;
 const left=trip?Math.max(0,Math.ceil(trip.arrival-(performance.now()+clockOffset)/1000)):0;
 const nearest=stop||world.places.reduce((a,b)=>Math.hypot(a.x-state.me.x,a.y-state.me.y)<Math.hypot(b.x-state.me.x,b.y-state.me.y)?a:b);
 $('stopName').textContent=trip?'Travelling to '+world.places[trip.destination].name+' · '+left+' s':stop?'Departing from '+stop.name:'Walk to '+nearest.name+' at '+nearest.x+', '+nearest.y+' to board.';
 const k=JSON.stringify([state.stop,state.routes,!!trip]);if(k===passageKey)return;passageKey=k;
 $('routes').textContent='';if(trip)return;
 for(const r of state.routes){const b=document.createElement('button'),title=document.createElement('span'),time=document.createElement('small');title.textContent=world.places[r.id].name;time.textContent=r.kind+' · '+r.seconds+' s';b.append(title,time);b.onclick=async()=>{if(operation)return;operation=true;b.disabled=true;try{accept(await post('travel',{destination:r.id}));$('travelError').textContent='';}catch(e){$('travelError').textContent=e.message;b.disabled=false;}finally{operation=false;}};$('routes').append(b);}
}
$('atlasPanel').addEventListener('keydown',e=>{if(e.key!=='Tab')return;const f=[...$('atlasPanel').querySelectorAll('button:not(:disabled),select')].filter(el=>!el.hidden);if(e.shiftKey&&document.activeElement===f[0]){e.preventDefault();f[f.length-1].focus();}else if(!e.shiftKey&&document.activeElement===f[f.length-1]){e.preventDefault();f[0].focus();}});

$('atlasBorders').onclick=()=>{showBorders=!showBorders;$('atlasBorders').setAttribute('aria-pressed',String(showBorders));drawMap();};

matchMedia('(pointer:coarse)').addListener(()=>{if(joined)resize()});

let waypoint=null,wayUser=null;
function loadWaypoint(name){
 if(wayUser===name)return;wayUser=name;waypoint=null;
 try{let v=JSON.parse(localStorage.getItem('waypoint/'+name));if(v&&Number.isFinite(v.x)&&Number.isFinite(v.y)&&typeof v.name==='string')waypoint=v;}catch(e){}
}
function putWaypoint(v){
 waypoint=v;try{localStorage.setItem('waypoint/'+wayUser,JSON.stringify(v))}catch(e){}
}
$('waySet').onclick=()=>{if(dest){putWaypoint({...dest,name:$('destName').textContent});closeMap()}};
$('wayInfo').onclick=()=>putWaypoint(null);
function drawWaypoint(){
 const el=$('wayInfo');el.hidden=!joined||!waypoint;if(el.hidden)return;
 const dx=waypoint.x-visual.x,dy=waypoint.y-visual.y,dist=Math.hypot(dx,dy);
 const direction=['E','SE','S','SW','W','NW','N','NE'][(Math.round(Math.atan2(dy,dx)/(Math.PI/4))+8)%8];
 const text=waypoint.name+' · '+(dist<1?'Arrived':Math.round(dist)+' tiles '+direction);
 if(el.textContent!==text)el.textContent=text;
 const x=(waypoint.x-camera.x)*24+cv.width/2,y=(waypoint.y-camera.y)*24+cv.height/2;
 if(x<0||y<0||x>cv.width||y>cv.height)return;
 g.save();g.strokeStyle='#fff4d3';g.lineWidth=2;g.beginPath();g.arc(x,y,7,0,Math.PI*2);g.stroke();g.font='bold 10px Georgia';g.textAlign='center';g.lineWidth=3;g.strokeStyle='#312918';g.strokeText(waypoint.name,x,y-13);g.fillStyle='#fff5d9';g.fillText(waypoint.name,x,y-13);g.restore();
}
cv.addEventListener('pointerup',async e=>{
 if(!joined||mapOpen||operation||e.button!==0||state.journey)return;
 const r=cv.getBoundingClientRect(),x=camera.x+((e.clientX-r.left)/r.width-.5)*cv.width/24,y=camera.y+((e.clientY-r.top)/r.height-.5)*cv.height/24;
 try{await post('navigate',{x,y})}catch(err){toast(err.message)}
});

$('gallery').onclick=async()=>{if(operation)return;operation=true;try{let s=await post('gallery');await preload(s.me.x,s.me.y);accept(s,true)}catch(e){toast(e.message)}finally{operation=false}};
