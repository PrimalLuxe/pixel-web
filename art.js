'use strict';
// Only images with a source record can reach the scene renderer. Verify the packed PNG before decoding it.
const Vault = (() => {
  let assets, sheet, sequences, proving;
  const pages=new Map();
  async function loadPage(name,page){
    const r=await fetch(page.path);if(!r.ok)throw Error('Missing registered page '+name);
    const bytes=await r.arrayBuffer(),hash=await crypto.subtle.digest('SHA-256',bytes);
    if(Array.from(new Uint8Array(hash),b=>b.toString(16).padStart(2,'0')).join('')!==page.sha256)throw Error('Invalid artwork '+name);
    pages.set(name,await createImageBitmap(new Blob([bytes],{type:'image/png'})));
  }
  function pose(action,dir,time){
    const facing=({up:'N',down:'S',left:'W',right:'E'})[dir]||'S',seq=proving.actions[action][facing];
    return seq.frames[Math.floor(time*seq.fps)%seq.frames.length];
  }
  const textures = new Map();
  async function load() {
    const response = await fetch('asset_registry.json');
    if (!response.ok) throw Error('The visual registry is unavailable.');
    const registry = await response.json();
    const res = await fetch(registry.atlas.path);
    if (!res.ok) throw Error('The registered artwork is unavailable.');
    const bytes = await res.arrayBuffer();
    const hash = await crypto.subtle.digest('SHA-256', bytes);
    const hex = Array.from(new Uint8Array(hash), b => b.toString(16).padStart(2,'0')).join('');
    if (hex !== registry.atlas.sha256) throw Error('The artwork failed its integrity check.');
    sheet = await createImageBitmap(new Blob([bytes], {type:'image/png'}));
    assets = new Map(Object.entries(registry.assets).filter(([, item])=>item.renderer_use!=='review only'));
    sequences = registry.sequences;
    for(const motion of Object.values(sequences))for(const key of motion.frames)if(!assets.has(key))throw Error('Unknown frame '+key);
    for (const [key, entry] of assets) {
      const [x,y,w,h]=entry.rect;
      if (![...registry.sources,...(registry.supplemental_sources||[])].some(s=>s.id===entry.source) || x<0 || y<0 || x+w>sheet.width || y+h>sheet.height) throw Error('Invalid source record for '+key);
    }
    proving=await (await fetch('assets/proving/registry.json')).json();
    await Promise.all(Object.entries(proving.pages).filter(([,p])=>p.active).map(([name,p])=>loadPage(name,p)));
    for(const [key,s] of Object.entries(proving.assets)){
      if(!pages.has(s.page))continue;
      const im=pages.get(s.page),[x,y,w,h]=s.rect;
      if(!proving.sources[s.source]||x+w>im.width||y+h>im.height)throw Error('Invalid proving ground crop '+key);
      assets.set(key,s);
    }
  }
  function record(key) {
    const entry=assets?.get(key);
    if (!entry) throw Error('Unregistered artwork: '+key);
    return entry.rect;
  }
  function draw(ctx,key,x,y,w,h,flip=false) {
    const rect=record(key),image=pages.get(assets.get(key).page)||sheet;
    if (flip) {ctx.save();ctx.translate(Math.round(x+w),Math.round(y));ctx.scale(-1,1);ctx.drawImage(image,...rect,0,0,Math.round(w),Math.round(h));ctx.restore();}
    else ctx.drawImage(image,...rect,Math.round(x),Math.round(y),Math.round(w),Math.round(h));
  }
  function anchor(key,name){const p=assets.get(key)?.anchors?.[name];if(!p)throw Error('Unknown attachment anchor '+key+'/'+name);return p;}
  function texture(key) {
    if (!textures.has(key)) {
      const [, ,w,h]=record(key), canvas=document.createElement('canvas');canvas.width=w;canvas.height=h;
      const ctx=canvas.getContext('2d',{willReadFrequently:true});
      draw(ctx,key,0,0,w,h);
      textures.set(key,{w,h,pixels:ctx.getImageData(0,0,w,h).data});
    }
    return textures.get(key);
  }
  function frame(name,index){const seq=sequences[name];if(!seq)throw Error('Unknown animation '+name);const length=seq.frames.length;return seq.frames[((index%length)+length)%length];}
  return {reviewClips:()=>Object.fromEntries(Object.entries(proving.actions).filter(([id])=>pages.has(id))),load,record,draw,texture,frame,anchor,pose};
})();
