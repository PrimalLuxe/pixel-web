'use strict';
const Scene = (() => {
  const TILE=24, PATCH=8, DENSITY=24, SIDE=PATCH*DENSITY;
  const groundCache=new Map();
  const names=['grass','earth','leaf','meadow','stream','stream','meadow','crop','gravel','gravel','sand','drygrass','leaf','gravel','cobbles'];
  let materials, metrics={};
  function num(x,y) {let h=Math.imul(x,374761393)+Math.imul(y,668265263);h=Math.imul(h^(h>>>13),1274126177);return (h>>>0)/4294967296;}
  // Blend translated copies in the overlap between source swatches. Each output color
  // comes from the corresponding, registered terrain material; no synthetic artwork.
  function seamless(name) {
    const src=Vault.texture(name), size=256, pixels=new Uint8ClampedArray(size*size*4),block=32;
    const variants=[src];
    if(name==='grass')variants.push(Vault.texture('meadow'));
    const offsets=Array.from({length:64},(_,i)=>[Math.floor(num(i,21)*200),Math.floor(num(i,33)*200),Math.floor(num(i,50)*variants.length)]);
    for(let y=0;y<size;y++)for(let x=0;x<size;x++){
      const a=x/block,b=y/block,ix=Math.floor(a),iy=Math.floor(b);
      let dx=a-ix,dy=b-iy;dx=dx*dx*(3-2*dx);dy=dy*dy*(3-2*dy);
      const index=(y*size+x)*4,colors=[0,0,0];
      for(let j=0;j<2;j++)for(let i=0;i<2;i++){
        const of=offsets[((iy+j)&7)*8+((ix+i)&7)],m=variants[of[2]];
        const u=x-(ix+i)*block+of[0]+m.w*2,v=y-(iy+j)*block+of[1]+m.h*2;
        // Mirror at the edges instead of bringing opposite edges of the source together.
        const ax=(u%(m.w*2)+m.w*2)%(m.w*2),ay=(v%(m.h*2)+m.h*2)%(m.h*2);
        const at=((ay<m.h?ay:2*m.h-ay-1)*m.w+(ax<m.w?ax:2*m.w-ax-1))*4;
        const weight=(i?dx:1-dx)*(j?dy:1-dy);
        for(let ch=0;ch<3;ch++)colors[ch]+=m.pixels[at+ch]*weight;
      }
      for(let ch=0;ch<3;ch++)pixels[index+ch]=colors[ch];pixels[index+3]=255;
    }
    // Suppress isolated grass flecks using neighboring source samples at the ground's display scale.
    if(['grass','meadow','leaf','drygrass','earth','cobbles','soil'].includes(name)){
      const original=pixels.slice();
      for(let y=0;y<size;y++)for(let x=0;x<size;x++)for(let c=0;c<3;c++){
        const k=(y*size+x)*4+c;
        const sample=(dx,dy)=>original[(((y+dy)&255)*size+((x+dx)&255))*4+c];
        pixels[k]=(original[k]*2+sample(3,1)+sample(-3,-1)+sample(1,-3)+sample(-1,3))/6;
      }
    }
    return {w:size,h:size,pixels};
  }
  function prepare() {
    const cache=new Map();
    materials=names.map(name=>{if(!cache.has(name))cache.set(name,seamless(name));return cache.get(name);});
    materials.push(seamless('deep'),seamless('gravel'));
    // Keep the furrows aligned across a whole field.
    materials[7]=Vault.texture('crop');
    const bank=seamless('sand'),sward=seamless('meadow');
    for(let i=0;i<bank.pixels.length;i+=4)for(let c=0;c<3;c++)bank.pixels[i+c]=bank.pixels[i+c]*.38+sward.pixels[i+c]*.62;
    materials[10]=bank;
    materials.push(seamless('soil'),seamless('earth'),seamless('loam'),Vault.texture('furrows'),Vault.texture('seedlings'));
    function tile(key,inset=0){
      const surface=document.createElement('canvas');surface.width=surface.height=32;
      const c=surface.getContext('2d');c.imageSmoothingEnabled=false;Vault.draw(c,key,-inset,-inset,32+2*inset,32+2*inset);
      return {w:32,h:32,pixels:c.getImageData(0,0,32,32).data};
    }
    materials[0]=tile('pg-grass');materials[14]=tile('pg-cobbles');
    const slate=seamless('pg-slate'),gallery=seamless('gravel'),wall=seamless('loam');
    for(let i=0;i<gallery.pixels.length;i+=4)for(let c=0;c<3;c++)
      gallery.pixels[i+c]=gallery.pixels[i+c]*.82+slate.pixels[i+c]*.18;
    const tidalWater=seamless('pg-deep'),tidalShelf=seamless('stream');
    // The swatch contains strong crossing highlights. Filter most of their contrast
    // across neighboring source pixels so a wide channel does not read as a grid.
    const original=tidalWater.pixels.slice();
    for(let y=0;y<256;y++)for(let x=0;x<256;x++)for(let c=0;c<3;c++){
      const at=(y*256+x)*4+c;
      let sum=0;
      for(const [dx,dy] of [[-6,-4],[4,-6],[6,4],[-4,6]])sum+=original[(((y+dy)&255)*256+((x+dx)&255))*4+c];
      tidalWater.pixels[at]=original[at]*.32+sum*.17;
    }
    materials.push(tidalWater,tidalShelf,seamless('pg-sand'),gallery,tidalShelf,wall);

  }
  function patch(bx,by) {
    const key=bx+','+by;
    if(groundCache.has(key))return groundCache.get(key);
    // A neighbor halo gives both sides of a patch the same terrain transitions.
    const stride=PATCH+4, grid=new Uint8Array(stride*stride);
    for(let j=0;j<stride;j++)for(let i=0;i<stride;i++){
      const c=cell(bx*PATCH+i-2,by*PATCH+j-2);
      if(!c)return null;
      let code=c[0];
      if(code===4){
        const x=bx*PATCH+i-2,y=by*PATCH+j-2;
        const surrounded=[[1,0],[-1,0],[0,1],[0,-1]].every(([dx,dy])=>[4,5].includes(cell(x+dx,y+dy)?.[0]));
        if(surrounded)code=15;
      }
      grid[j*stride+i]=code;
    }
    const canvas=document.createElement('canvas'); canvas.width=canvas.height=SIDE;
    const ctx=canvas.getContext('2d'), frame=ctx.createImageData(SIDE,SIDE),out=frame.data;
    for(let py=0;py<SIDE;py++)for(let px=0;px<SIDE;px++){
      const gx=bx*SIDE+px,gy=by*SIDE+py;
      const warpX=.16*Math.sin(gy*.071)+.08*Math.sin(gx*.16+gy*.124);
      const warpY=.15*Math.cos(gx*.057)+.08*Math.cos(gy*.11-gx*.158);
      const fx=(px+.5)/DENSITY-.5+warpX,fy=(py+.5)/DENSITY-.5+warpY;
      const ix=Math.floor(fx),iy=Math.floor(fy);
      const tx=Math.max(0,Math.min(1,(fx-ix-.08)/.84)),ty=Math.max(0,Math.min(1,(fy-iy-.08)/.84));
      const id=(iy+2)*stride+ix+2,code=grid[id];
      const idx=(py*SIDE+px)*4;
      const u=Math.floor(gx*32/DENSITY),v=Math.floor(gy*32/DENSITY);
      function sample(t,weight){
        if(!weight)return;
        const m=materials[t], mx=((u%m.w)+m.w)%m.w,my=((v%m.h)+m.h)%m.h,at=(my*m.w+mx)*4;
        red+=m.pixels[at]*weight;green+=m.pixels[at+1]*weight;blue+=m.pixels[at+2]*weight;
      }
      let red=0,green=0,blue=0;
      sample(code,(1-tx)*(1-ty));sample(grid[id+1],tx*(1-ty));sample(grid[id+stride],(1-tx)*ty);sample(grid[id+stride+1],tx*ty);
      out[idx]=red;out[idx+1]=green;out[idx+2]=blue;out[idx+3]=255;
    }
    ctx.putImageData(frame,0,0);groundCache.set(key,canvas);
    if(groundCache.size>190)groundCache.delete(groundCache.keys().next().value);
    return canvas;
  }
  const actorClocks=new Map();
  function poseTime(o,motion,now){
    const id=o.human?o.patrol:o.label;
    let clock=actorClocks.get(id);
    if(!clock||now-clock.last>500||clock.motion!==motion){
      clock={phase:0,last:now,x:o.x,y:o.y,motion};
      actorClocks.set(id,clock);
    }
    const distance=Math.hypot(o.x-clock.x,o.y-clock.y);
    if(motion==='idle')clock.phase+=Math.max(0,Math.min(100,now-clock.last))/1000;
    else if(distance<3)clock.phase+=distance/(motion==='run'?4.875:3.25);
    clock.x=o.x;clock.y=o.y;clock.last=now;
    return clock.phase;
  }
  function drawObj(o, left, top, now) {
    let key=o.asset,x=o.x,y=o.y,flip=!!o.mirror,phase=((now+clockOffset)/1000)+num(Math.floor(x*10),Math.floor(y*10))*15;
    if(o.action==='walk'&&!o.human){
      const t=phase%(o.travel*2+2),span=o.travel;
      const moving=t<span||(t>=span+1&&t<2*span+1);
      const offset=t<span?t:t<span+1?span:t<2*span+1?span-(t-span-1):0;
      flip=t>=span+1; x+=offset;
      key=key==='walker'?(moving?Vault.frame('walk',Math.floor(t*6)):'walker0'):Vault.frame('dog',moving?Math.floor(t*6):0);
    }else if(o.action==='graze'||o.action==='forage'){
      key=Vault.frame(key,Math.floor(phase*3));
    }
    if(key==='player'||o.human){
      const kit=o.appearance==='cloak'?'shield':'unarmed';
      const motion=!o.moving?'idle':o.running&&kit==='unarmed'?'run':'walk';
      key=Vault.pose(kit+'_'+motion,o.dir,poseTime(o,motion,now));flip=false;
    }
    const [, ,w,h]=Vault.record(key);
    let height,width;
    if(o.height){height=TILE*(o.human||o.asset==='player'?2.75:o.height);width=height*w/h;
      if(o.asset==='peck'||o.asset==='sheep'||o.asset==='dog'){
        const [, ,rw,rh]=Vault.record(o.asset+'0');width=o.height*TILE*rw/rh;height=width*h/w;
      }
    }else{width=o.width*TILE;height=width*h/w;}
    let sx=x*TILE-left,sy=y*TILE-top;
    const deck=world.places[world.benchmark].crossing;
    const ratio=(x-deck.x)/deck.width+.5;
    const onDeck=o.asset==='player' && ratio>=0 && ratio<=1 && Math.abs(y-deck.y)<=deck.halfLane;
    if(onDeck){
      let upper=1;while(upper<deck.profile.length-1 && deck.profile[upper][0]<ratio)upper++;
      const [a,av]=deck.profile[upper-1],[b,bv]=deck.profile[upper];
      sy-=TILE*(av+(bv-av)*(ratio-a)/(b-a));
    }
    if(o.asset==='player'||o.human){
      const feet=Vault.anchor(key,'feet');
      sx+=width*(.5-feet[0]);sy+=height*(1-feet[1]);
      metrics.characters.push({key,x,y,local:!!o.local,human:!!o.human});
    }
    const crossing=o.asset==='player' && (world.bridges||[]).find(d=>Math.abs(y-d.y)<1.4 && Math.abs(x-d.x)<d.width*.51);
    if(crossing){
      const bw=crossing.width*TILE, rect=Vault.record(crossing.asset), bh=bw*rect[3]/rect[2];
      const u=Math.max(0,Math.min(1,(x-crossing.x)/crossing.width+.5));
      const lift=Math.sin(Math.PI*u);
      sy+=crossing.width*.16*TILE-bh*(.19+.48*lift);
    }
    Vault.draw(g,key,sx-width/2,sy-height,width,height,flip);
    if(crossing){
      const bw=crossing.width*TILE,rect=Vault.record(crossing.asset),bh=bw*rect[3]/rect[2];
      const ox=crossing.x*TILE-left-bw/2,oy=(crossing.y+crossing.width*.16)*TILE-top-bh;
      const edge=crossing.asset==='log-span' ? [[0,.72],[.25,.57],[.62,.31],[1,.34]] : [[0,.83],[.16,.62],[.30,.48],[.49,.37],[.68,.34],[.83,.47],[1,.62]];
      g.save();g.beginPath();g.rect(Math.round(sx-width/2),Math.round(sy-height),Math.round(width),Math.round(height));g.clip();
      g.beginPath();edge.forEach(([a,b],i)=>i?g.lineTo(ox+a*bw,oy+b*bh):g.moveTo(ox+a*bw,oy+b*bh));g.lineTo(ox+bw,oy+bh);g.lineTo(ox,oy+bh);g.closePath();g.clip();
      Vault.draw(g,crossing.asset,ox,oy,bw,bh);g.restore();
    }
    if(onDeck){
      const [, ,rw,rh]=Vault.record(deck.foreground),bw=deck.width*TILE,bh=bw*rh/rw;
      g.save();g.beginPath();g.rect(Math.round(sx-width/2),Math.round(sy-height),Math.round(width),Math.round(height));g.clip();
      Vault.draw(g,deck.foreground,(deck.x-deck.width/2)*TILE-left,deck.anchorY*TILE-top-bh,bw,bh);g.restore();
    }
    if(o.label && !o.local){
      g.font='bold 9px Georgia';g.textAlign='center';g.strokeStyle='#302316';g.lineWidth=2.6;
      g.strokeText(o.label,sx,sy-height-4);g.fillStyle='#fff5db';g.fillText(o.label,sx,sy-height-4);
    }
  }
  function patrol(o,now){
    const points=o.patrol, stops=[...points,...points.slice(0,-1).reverse()];
    const offset=num(Math.floor(o.x*10),Math.floor(o.y*10))*47, speed=1.55;
    const walk=stops.slice(1).map((p,i)=>Math.hypot(p[0]-stops[i][0],p[1]-stops[i][1])/speed);
    const pause=1.3+offset%2.4;
    let t=((now+clockOffset)/1000+offset)%(walk.reduce((a,b)=>a+b,0)+pause*walk.length);
    for(let i=0;i<walk.length;i++){
      const a=stops[i],b=stops[i+1],dx=b[0]-a[0],dy=b[1]-a[1];
      if(t<=walk[i]+pause||i===walk.length-1){
        const u=Math.min(1,t/walk[i]);
        return {...o,phase:offset,x:a[0]+dx*u,y:a[1]+dy*u,dir:Math.abs(dx)>Math.abs(dy)?(dx>0?'right':'left'):(dy>0?'down':'up'),moving:t<walk[i]};
      }
      t-=walk[i]+pause;
    }
  }
  function inView(o,x0,y0,x1,y1){
    if(o.human&&!o.bounds){
      const xs=o.patrol.map(p=>p[0]),ys=o.patrol.map(p=>p[1]);
      o.bounds=[Math.min(...xs)-2.4,Math.min(...ys)-4.65,Math.max(...xs)+2.4,Math.max(...ys)+1];
    }
    if(!o.bounds){
      const representative={walker:'walker0',sheep:'sheep0',peck:'peck0',dog:'dog0'}[o.asset]||o.asset;
      const rect=Vault.record(representative),w=o.width||o.height*rect[2]/rect[3],h=o.height||w*rect[3]/rect[2];
      const pad=o.action ? .42 : .10;
      o.bounds=[o.x-w/2-pad,o.y-h-pad,o.x+w/2+(o.travel||0)+pad,o.y+pad];
    }
    const [l,t,r,b]=o.bounds;return l<x1&&r>x0&&t<y1&&b>y0;
  }
  function interior(x,y){
    return (world.galleries||[]).find(q=>x>q.bounds[0]&&x<q.bounds[2]&&y>q.bounds[1]&&y<q.bounds[3]);
  }
  const shade=document.createElement('canvas');
  function lightGallery(room,objects,left,top){
    if(shade.width!==cv.width||shade.height!==cv.height){shade.width=cv.width;shade.height=cv.height}
    const c=shade.getContext('2d');
    c.clearRect(0,0,shade.width,shade.height);
    c.fillStyle='rgba(14,18,25,.78)';c.fillRect(0,0,shade.width,shade.height);
    c.globalCompositeOperation='destination-out';
    function pool(x,y,r,strength){
      const px=x*TILE-left,py=y*TILE-top,rad=r*TILE;
      const light=c.createRadialGradient(px,py,0,px,py,rad);
      light.addColorStop(0,'rgba(0,0,0,'+strength+')');light.addColorStop(1,'transparent');
      c.fillStyle=light;c.fillRect(px-rad,py-rad,2*rad,2*rad);
    }
    pool(room.exit[0],room.exit[1],7,.87);
    for(const obj of objects)if(['pg-lamp','pg-torch'].includes(obj.asset))pool(obj.x,obj.y-1,5,.94);
    c.globalCompositeOperation='source-over';
    g.drawImage(shade,0,0);
  }
  let lastLoad='', lastRetry=0;
  function render(now) {
    const began=performance.now();metrics={objects:0,characters:[]};
    const left=Math.round(camera.x*TILE-cv.width/2),top=Math.round(camera.y*TILE-cv.height/2);
    const x0=Math.floor(left/TILE),x1=Math.ceil((left+cv.width)/TILE),y0=Math.floor(top/TILE),y1=Math.ceil((top+cv.height)/TILE);
    const loX=Math.floor((x0-20)/64),hiX=Math.floor((x1+20)/64),loY=Math.floor((y0-8)/64),hiY=Math.floor((y1+22)/64);
    const signature=[loX,hiX,loY,hiY].join('/');
    if(signature!==lastLoad||now-lastRetry>2300){
      lastLoad=signature;lastRetry=now;const req=[];
      for(let j=loY;j<=hiY;j++)for(let i=loX;i<=hiX;i++)req.push(loadChunk(i,j));
      Promise.all(req).catch(()=>{lastLoad='';});
    }
    g.clearRect(0,0,cv.width,cv.height);let missing=false;
    for(let j=Math.floor(y0/PATCH);j<=Math.floor(y1/PATCH);j++)for(let i=Math.floor(x0/PATCH);i<=Math.floor(x1/PATCH);i++){
      const tile=patch(i,j);if(!tile){missing=true;continue;}
      g.drawImage(tile,i*PATCH*TILE-left,j*PATCH*TILE-top,PATCH*TILE,PATCH*TILE);
    }
    $('streamStatus').hidden=!missing;
    const objects=[],room=interior(camera.x,camera.y);
    for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){
      const c=cell(x,y);
      if([4,22,23].includes(c?.[0])&&num(x,y)<.045){
        const phase=(((now+clockOffset)/1000+num(y,x)*8)%4.8);
        if(phase<1.6){
          const key=Vault.frame('ripple',Math.min(6,Math.floor(phase/.23)));
          const [, ,w,h]=Vault.record(key),unit=TILE*.98/125;
          Vault.draw(g,key,(x+.5)*TILE-left-w*unit/2,(y+.55)*TILE-top-h*unit/2,w*unit,h*unit);
        }
      }
    }
    for(let j=loY;j<=hiY;j++)for(let i=loX;i<=hiX;i++){
      const chunk=chunks.get(i+','+j); if(!chunk)continue;
      for(const obj of chunk.objects){
        if(room&&!interior(obj.x,obj.y))continue;
        if(inView(obj,x0,y0,x1,y1))objects.push(obj.human?patrol(obj,now):obj);
      }
    }
    if(joined&&state&&visual){
      for(const p of [...state.players.map(p=>displayedPeer(p,now)),{...state.me,...visual}]){
        if(p.aboard){
          objects.push({asset:'pg-skiff',x:p.x,y:p.y+.9,width:3.8,vessel:true,mirror:p.heading<0});
        }
        objects.push({asset:'player',x:p.x,y:p.y-(p.aboard ? .46 : 0),height:1.28,dir:p.dir,appearance:p.appearance,moving:p.moving,running:p.running,label:p.name,local:p.name===state.me.name});
      }
    }
    for(const [id,clock] of actorClocks)if(now-clock.last>2000)actorClocks.delete(id);
    objects.sort((a,b)=>((a.asset==='footbridge'||a.deck||a.vessel)?-1e5:a.y)-((b.asset==='footbridge'||b.deck||b.vessel)?-1e5:b.y));
    metrics.objects=objects.length;
    for(const obj of objects){
      const canopy=['oak','linden','birch','pine','fir','willow','blossom','orchard','maple','copper','copse'].includes(obj.asset);
      const obscures=joined&&visual&&canopy&&obj.y>visual.y&&obj.y-visual.y<obj.width*.72&&Math.abs(visual.x-obj.x)<obj.width*.33;
      if(obscures)g.globalAlpha=.66;
      drawObj(obj,left,top,now);
      if(obscures)g.globalAlpha=1;
    }
    // Real ambient frames. Time slots agree between clients without spawning network entities.
    const clock=(now+clockOffset)/1000,wet=(Math.floor(clock/56)%4===3);
    for (const obj of objects) {
      if(!['oak','linden','orchard','maple'].includes(obj.asset))continue;
      const phase=(clock+num(Math.floor(obj.x*8),Math.floor(obj.y*8))*14)%10;
      if(phase>2.1)continue;
      const frame=Vault.frame('leafdrift',Math.min(5,Math.floor(phase/0.35)));
      const [, ,w,h]=Vault.record(frame),scale=TILE*.30/22;
      Vault.draw(g,frame,(obj.x+phase*.4)*TILE-left,(obj.y-1.9+phase*.85)*TILE-top,w*scale,h*scale);
    }
    if(wet&&!room){
      for(let y=Math.floor((y0-1)/2)*2;y<y1+2;y+=2)for(let x=Math.floor((x0-2)/2)*2;x<x1+2;x+=2){
        const phase=(clock*4+num(x,y)*13)%1;
        const frame=Vault.frame('rain',Math.floor(phase*8)),[, ,w,h]=Vault.record(frame);
        Vault.draw(g,frame,(x+num(y,x)-phase*.24)*TILE-left,(y+phase)*TILE-top,w*.65,h*.65);
      }
    }
    if(room)lightGallery(room,objects,left,top);
    metrics.drawMs=performance.now()-began;
  }
  return {prepare,render,interior,stats:()=>metrics,cacheSize:()=>groundCache.size};
})();
