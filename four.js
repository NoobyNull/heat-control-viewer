// One to four chained boxes on a long heater strip. The control and link logic is control.wasm, built from the
// controller's own source; this file draws it and passes the controls through.
import * as THREE from 'three';
import * as sim from './sim.js';
const U=4,NC=168,V3=(...a)=>new THREE.Vector3(...a),mm=(v,a,b)=>Math.max(a,Math.min(b,v)),$=s=>document.querySelector(s);
const ST=['READY','HEAT','SOAK','COOLING','DONE','TUNE','FAULT'],FL=['','NO SENSOR','TOO HOT','NOT HEATING','TOO MANY AMPS','BAD SETTINGS','TUNE FAILED','UNBALANCED','LINK LOST','OTHER BOX'];
const COL=['#d55e00','#0072b2','#00875f','#a4509a'];
export async function make({S,geos,world,camera,wasm,view,std,ramp}){
  const x=(await WebAssembly.instantiate(wasm)).instance.exports,root=new THREE.Group();root.visible=false;world.add(root);
  const F=(p,n)=>new Float32Array(x.memory.buffer,p,n);
  const s={n:4,len:42,link:true,spots:[],mm:6.35,mat:'al',err:0,hold:93,trip:100,stop:false,run:null,past:null,label:'',plot:'strip',ran:false};
  const MAT={al:[167,2700*896,0xb9bdc2],cu:[388,8940*385,0xc07a4e],br:[120,8530*375,0xcaa95a]};
  // ---- simulation
  const info=()=>{const f=F(x.info(),160);return Array.from({length:s.n},(_,u)=>{const o=f.subarray(u*40,u*40+40);return{st:s.stop&&ST[o[0]]!='FAULT'?'FAULT':ST[o[0]],why:s.stop?'STOPPED':FL[o[1]],lo:o[2],hi:o[3],pw:Math.round(o[4]*100),soak:o[5],master:!!o[6],k:[o[7],o[8],o[9]],wait:!!o[10],ease:!!o[11],t:o[12],p:[...o.subarray(13,17)],real:[...o.subarray(17,21)],pos:[...o.subarray(21,25)]}})};
  const busy=()=>info().some(b=>/HEAT|SOAK|TUNE/.test(b.st));
  const put=()=>{for(let i=0;i<6;i++){const c=s.spots[i];x.setSpot(i,c?1:0,c?c.x:0,c&&c.kind=='loss'?1:0,c?c.size:0)}};
  const fresh=()=>{x.units(s.n);x.linked(s.link?1:0);const[k,v]=MAT[s.mat];x.metal(s.mm,k,v);x.limits(s.hold,s.trip);x.ramp?.(s.ramp||0);x.setup(s.len,s.len<40?1:0)};
  const keep=()=>{if(s.run?.t.length>8&&s.run.label!='Auto-tune')s.past=s.run};
  const cool=()=>{keep();x.stop();x.reset();s.stop=false;put();x.room();fresh();s.run=null;s.ran=false};
  const rec=label=>{s.run={label,t:[],u:[[],[],[],[]],arr:[0,0,0,0],peak:0,end:0}};
  const tick=n=>{while(n>0){const k=Math.min(n,10);x.tick(k);n-=k;if(!s.run)continue;const I=info(),r=s.run,on=I.some(b=>/HEAT|SOAK|TUNE/.test(b.st));if(on)r.end=I[0].t;
    I.forEach((b,u)=>{if(b.st=='SOAK'&&!r.arr[u])r.arr[u]=b.t;if(on)r.peak=Math.max(r.peak,b.hi)});if(on||I[0].t<r.end+40){r.t.push(I[0].t);I.forEach((b,u)=>r.u[u].push(b.lo))}}};
  const start=()=>{if(s.stop)return;if(busy())return;if(s.ran)cool();rec((s.n<2?'One unit':s.link?'Linked':'Not linked')+(info()[0].k[0]<.0501?'':', tuned'));x.start(s.n-1);s.ran=true};
  const tune=()=>{if(s.stop||busy())return;cool();rec('Auto-tune');x.tune();s.ran=true};
  const err=n=>{s.err=n;x.errors(n?1:0);x.calibrate(n>1?1:0)};
  const stop=()=>{s.stop=!s.stop;if(s.stop)x.stop();else{x.reset();fresh();s.run=null;s.ran=false}};
  // ---- boxes: the outside of the same model, drawn four times
  const inst=[],lamp={},M=new THREE.Matrix4(),glass=[];
  S.bodies.forEach(b=>{const n=S.parts[b.q].n;if(b.a<1||b.a>3||/^TC |Standoff|Mounting|Probe lead|Encoder|contacts/i.test(n))return;
    const im=new THREE.InstancedMesh(geos[b.p],std({color:0xffffff,clippingPlanes:[]}),U);im.frustumCulled=false;im.userData.M=b.M;for(let u=0;u<U;u++)im.setColorAt(u,b.col);root.add(im);inst.push(im);
    if(/^(out[12]|unit)$/.test(b.k)){lamp[b.k]=im;im.material=new THREE.MeshBasicMaterial({toneMapped:false})}});
  const scr=Array.from({length:U},()=>{const c=document.createElement('canvas');c.width=128;c.height=64;const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.magFilter=THREE.NearestFilter;t.minFilter=THREE.LinearFilter;t.generateMipmaps=false;
    const m=new THREE.Mesh(new THREE.PlaneGeometry(55,27.5).rotateX(Math.PI/2),new THREE.MeshBasicMaterial({map:t,toneMapped:false}));root.add(m);return{c,t,m}});
  // ---- strips
  const hc=document.createElement('canvas');hc.width=NC;hc.height=1;const hx=hc.getContext('2d'),im=hx.createImageData(NC,1),ht=new THREE.CanvasTexture(hc);ht.colorSpace=THREE.SRGBColorSpace;ht.generateMipmaps=false;ht.minFilter=ht.magFilter=THREE.LinearFilter;
  const box=(c,o)=>new THREE.Mesh(new THREE.BoxGeometry(1,1,1),std({color:c,clippingPlanes:[],...o})),pads=[],plates=[],heats=[];
  for(let u=0;u<U;u++){const p=box(0xb8391b,{roughness:.8,metalness:0}),q=box(0xb9bdc2,{metalness:.6,roughness:.35}),g=new THREE.PlaneGeometry(1,1),uv=g.attributes.uv;for(let i=0;i<4;i++)uv.setX(i,(u+(uv.getX(i)*41+.5)/42)/U);const h=new THREE.Mesh(g,new THREE.MeshBasicMaterial({map:ht,toneMapped:false}));root.add(p,q,h);pads.push(p);plates.push(q);heats.push(h)}
  const wires=new THREE.Group(),lumps=new THREE.Group();root.add(wires,lumps);
  const wm=c=>std({color:c,roughness:.6,metalness:0,clippingPlanes:[]}),black=wm(0x1b1b1c),blue=wm(0x2f7fd0),brown=wm(0x7a4a22),tipM=std({color:0xe6e8ea,metalness:.9,roughness:.25,clippingPlanes:[]});
  const tube=(pts,r,m,n=36)=>{const t=new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts,false,'centripetal'),n,r,7),m);t.frustumCulled=false;return t};
  const WY=-190,WD=50.8,geo={};
  const X=f=>{const u=mm(Math.floor(f*s.n),0,s.n-1);return geo.x0+u*(geo.seg+geo.gap)+(f*s.n-u)*geo.seg},zt=()=>2+s.mm;
  function layout(){const seg=s.len*25.4,gap=s.len<40?0:8,pitch=s.len<40?350:seg+gap;Object.assign(geo,{seg,gap,pitch,x0:-(seg*s.n+gap*(s.n-1))/2});inst.forEach(i=>i.count=s.n);for(let u=0;u<U;u++){const on=u<s.n;scr[u].m.visible=pads[u].visible=plates[u].visible=heats[u].visible=on;rows[u].parentNode.hidden=!on}plot.querySelector('#units').style.gridTemplateColumns=`repeat(${s.n},1fr)`;
    for(let u=0;u<U;u++){geo['b'+u]=(u-(s.n-1)/2)*pitch-152.4;inst.forEach(i=>{M.makeTranslation(geo['b'+u],0,0).multiply(i.userData.M);i.setMatrixAt(u,M);i.instanceMatrix.needsUpdate=true});
      scr[u].m.position.set(geo['b'+u]+S.geo.oled[0],-1.2,S.geo.oled[1]);const cx=geo.x0+u*(seg+gap)+seg/2;pads[u].scale.set(seg-2*(gap>0),WD+4,2);pads[u].position.set(cx,WY,1);plates[u].scale.set(seg-.5,WD,s.mm);plates[u].position.set(cx,WY,2+s.mm/2);plates[u].material.color.set(MAT[s.mat][2]);heats[u].scale.set(seg,WD-4,1);heats[u].position.set(cx,WY,zt()+.4)}
    wire();dirtySpots()}
  function wire(){wires.children.forEach(m=>m.geometry.dispose());wires.clear();const I=info();
    for(let u=0;u<s.n;u++){const b=geo['b'+u],ox=b+S.geo.outlet[0]-17.4,oz=S.geo.outlet[1],plug=new THREE.Mesh(new THREE.BoxGeometry(26,24,22),black);plug.position.set(ox,-20,oz);const px=geo.x0+u*(geo.seg+geo.gap)+geo.seg*.12;wires.add(plug,tube([V3(ox,-30,oz),V3(ox,-62,oz-20),V3((ox+px)/2,-100,6),V3(px,-130,4),V3(px,WY+26,2)],3.4,black));
      I[u].pos.forEach((p,i)=>{const jy=[110,110,140,140][i],jz=i%2?55:82,X0=b+304.8,tx=X((u+p)/s.n),tip=new THREE.Mesh(new THREE.SphereGeometry(4,16,12),tipM);tip.position.set(tx,WY,zt()+2.5);wires.add(tip,tube([V3(X0+18,jy,jz),V3(X0+38,jy-12,jz*.8),V3(X0+34,-30-i*7,14),V3(mm(tx,Math.min(tx,X0+20),Math.max(tx,X0+20)),-90-i*9,8),V3(tx,-135,14+i*2),V3(tx,WY+14,zt()+9),V3(tx,WY,zt()+3)],1.7,brown))});
      if(u<s.n-1&&s.link){const n=geo['b'+(u+1)],g=n-b-304.8,L=b+304.8;wires.add(tube([V3(L+16,234,104),V3(L+34,234,103),V3(L+g*.3,234,104-Math.min(60,g*.12)),V3(L+g*.7,234,104-Math.min(60,g*.12)),V3(n-34,234,103),V3(n-16,234,104)],4.5,blue,60))}}}
  const lumpG=new THREE.BoxGeometry(25.4,46,1).translate(0,0,.5),ringG=new THREE.RingGeometry(19,23,40);
  function dirtySpots(){lumps.children.forEach(m=>m.material.dispose());lumps.clear();s.spots.forEach(c=>{const l=c.kind=='loss',m=new THREE.Mesh(l?ringG:lumpG,l?new THREE.MeshBasicMaterial({color:0x4db4ff,side:THREE.DoubleSide,toneMapped:false}):std({metalness:.1,clippingPlanes:[]}));if(!l)m.scale.z=Math.max(4,c.size*453.6/2.7e-3/(25.4*46));lumps.add(m)});seat()}
  const seat=()=>lumps.children.forEach((m,i)=>m.position.set(X(s.spots[i].x),WY,zt()+.7));
  // ---- plot under the view: along the strip, or over time
  const plot=document.createElement('div');plot.id='plot';plot.hidden=true;plot.innerHTML='<div id="units">'+COL.map((c,u)=>`<div style="--c:${c}"><b>Unit ${u+1}</b><span></span></div>`).join('')+'</div><div id="pw"><canvas role="img"></canvas></div>';view.append(plot);
  const pw=plot.querySelector('#pw'),pc=pw.firstChild,g2=pc.getContext('2d'),rows=[...plot.querySelectorAll('#units span')];
  const mkH=(cls)=>{const b=document.createElement('button');b.className='ph '+cls;pw.append(b);return b},pH=Array.from({length:16},()=>mkH('pr')),cH=Array.from({length:6},()=>mkH('cs'));
  const L=34,R=10,TP=8,BT=36;let W=0,H=0,T0=20,T1=112;const px=f=>L+f*(W-L-R),py=t=>TP+(1-(mm(t,T0,T1)-T0)/(T1-T0))*(H-TP-BT);
  const drag=(b,set,get)=>{let on=0;b.onpointerdown=e=>{b.setPointerCapture(e.pointerId);on=1;e.stopPropagation()};b.onpointermove=e=>{if(on)set((e.clientX-pw.getBoundingClientRect().left-L)/(W-L-R))};b.onpointerup=b.onpointercancel=()=>on=0;b.onkeydown=e=>{const d={ArrowLeft:-.005,ArrowRight:.005}[e.key];if(d){e.preventDefault();set(get()+d)}}};
  const setP=(u,i,f)=>{x.probe(u,i,mm(f*s.n-u,.02,.98));wire()},moveSpot=(i,f)=>{s.spots[i].x=mm(f,.006,.994);put();seat()};
  pH.forEach((b,k)=>{const u=k>>2,i=k&3;drag(b,f=>setP(u,i,f),()=>(u+info()[u].pos[i])/s.n)});cH.forEach((b,i)=>drag(b,f=>moveSpot(i,f),()=>s.spots[i].x));
  const css=n=>getComputedStyle(document.documentElement).getPropertyValue(n).trim();
  function draw(I){const w=pw.clientWidth,h=pw.clientHeight,d=Math.min(devicePixelRatio,2);if(!w)return;if(w!=W||h!=H||pc.width!=w*d){W=w;H=h;pc.width=w*d;pc.height=h*d}g2.setTransform(d,0,0,d,0,0);g2.clearRect(0,0,w,h);
    const ink=css('--ink'),mute=css('--mute'),line=css('--line');g2.font='12px system-ui,sans-serif';g2.lineWidth=1;g2.textBaseline='middle';
    const tn=s.plot=='time'&&s.run?.label=='Auto-tune',mid=s.hold-15,zm=s.err&&s.plot=='strip'&&I.every(b=>b.lo>s.hold-6);[T0,T1]=tn?[mid-6,mid+6]:zm?[s.hold-9,s.hold+9]:[Math.min(20,s.hold-73),Math.max(112,s.trip+8)];const top=Math.min(s.trip,T1),y1=py(top),y0=py(s.hold-3);g2.fillStyle='#d55e0022';if(!tn)g2.fillRect(L,y1,w-L-R,y0-y1);g2.fillStyle=mute;g2.textAlign='right';for(const t of tn?[mid-4,mid,mid+4]:zm?[s.hold-7,s.hold-3,s.hold,s.hold+4]:[25,50,75,s.hold-3].filter((t,i,a)=>zm||i==3||t<a[3]-9))g2.fillText(t.toFixed(0)+'°',L-5,py(t));
    g2.strokeStyle='#c3241a';g2.setLineDash([5,4]);if(tn){g2.strokeStyle=mute}g2.beginPath();{const y=tn?py(mid):y1;g2.moveTo(L,y);g2.lineTo(w-R,y)}g2.stroke();g2.setLineDash([]);
    if(s.plot=='strip'){const T=F(x.temps(),NC);g2.strokeStyle=line;for(let u=1;u<s.n;u++){g2.beginPath();g2.moveTo(px(u/s.n),TP);g2.lineTo(px(u/s.n),h-BT);g2.stroke()}
      for(let u=0;u<s.n;u++){g2.strokeStyle=COL[u];g2.lineWidth=2.5;g2.beginPath();for(let i=0;i<42;i++){const n=u*42+i;g2[i?'lineTo':'moveTo'](px((n+.5)/(42*s.n)),py(T[n]))}g2.stroke()}
      g2.textAlign='left';g2.fillStyle=mute;if(!s.spots.length)g2.fillText('Position along the strips. Drag a dot to move a probe.',L,h-12)}
    else{const r=s.run,q=s.past,tm=Math.max(120,r?.t.at(-1)||0,q&&q.label!='Auto-tune'&&r?.label!='Auto-tune'?q.t.at(-1):0);const xx=t=>L+t/tm*(w-L-R),dl=(r,dash)=>r.u.forEach((a,u)=>{if(!a.length)return;g2.strokeStyle=COL[u];g2.lineWidth=dash?1.5:2.5;g2.globalAlpha=dash?.6:1;g2.setLineDash(dash?[3,4]:[]);g2.beginPath();let up=0;a.forEach((v,i)=>{if(v<T0)return;g2[up?'lineTo':'moveTo'](xx(r.t[i]),py(v));up=1});g2.stroke()});
      const cmp=q&&r&&q.label!='Auto-tune'&&r.label!='Auto-tune';if(cmp)dl(q,1);if(r)dl(r);g2.globalAlpha=1;g2.setLineDash([]);g2.fillStyle=mute;g2.textAlign='center';for(let k=1;k<5;k++)g2.fillText((tm*k/5/60).toFixed(1)+' min',xx(tm*k/5),h-BT+9);
      g2.textAlign='left';g2.fillText(r?(cmp?`Solid: ${r.label.toLowerCase()}. Dashed: the run before, ${q.label.toLowerCase()}.`:tn?'Coldest probe of each unit, zoomed in. The heater flips each time it crosses the dashed line.':'Coldest probe of each unit. Red line: high trip.'):'Start a run to draw the curves.',L,h-7)}
    pH.forEach((b,k)=>{const c=I[k>>2],i=k&3;b.hidden=!c||s.plot!='strip';if(b.hidden)return;b.style.transform=`translate(${px(((k>>2)+c.pos[i])/s.n)}px,${py(c.p[i])}px)`;b.style.setProperty('--c',COL[k>>2]);b.setAttribute('aria-label',`Unit ${(k>>2)+1} probe ${'ABCD'[i]}, ${c.p[i].toFixed(1)} degrees. Arrow keys move it`)});
    const sp=F(x.spots(),36);cH.forEach((b,i)=>{const c=s.spots[i];b.hidden=!c||s.plot!='strip';if(b.hidden)return;b.style.transform=`translate(${px(c.x)}px,${h-15}px)`;const t=sp[i*6+4].toFixed(0)+'°';if(b.textContent!=t){b.textContent=t;b.setAttribute('aria-label',`Cold spot ${i+1}, ${t}. Arrow keys move it`)}})}
  // ---- every frame
  const C=new THREE.Color(),lit=(k,u,c)=>{if(!lamp[k])return;lamp[k].setColorAt(u,C.set(c||0x4a4e52));lamp[k].instanceColor.needsUpdate=true};
  function paint(n,peek=-1){const I=info(),T=F(x.temps(),NC);for(let i=0;i<NC;i++){im.data.set(ramp(T[i]),i*4);im.data[i*4+3]=255}hx.putImageData(im,0,0);ht.needsUpdate=true;
    const sp=F(x.spots(),36);lumps.children.forEach((m,i)=>{if(s.spots[i].kind!='loss')m.material.color.setRGB(...ramp(sp[i*6+4]).map(v=>v/255),THREE.SRGBColorSpace)});
    I.forEach((b,u)=>{lit('out1',u,sim.light(sim.outletCode(true,/HEAT|SOAK|TUNE/.test(b.st),b.pw>0,b.hi),n));lit('out2',u,0);b.code=sim.unitCode([b],s);lit('unit',u,sim.light(peek<0?b.code:peek,n));
      sim.render(scr[u].c,{scr:'run',view:b.st=='TUNE'?1:0,Z:[{i:0,n:4,st:b.st=='COOLING'?'COOLING':b.st,p:b.p,soak:b.soak,pw:b.pw,ez:b.ease?.5:1,hist:s.run?s.run.u[u].filter((_,i)=>i%3==0):[],why:b.why,more:b.why=='STOPPED'?'TWIST RED BUTTON':b.why=='UNBALANCED'?'COLD SPOT TOO BIG':'CHECK EACH BOX'}]});scr[u].t.needsUpdate=true;
      const w=b.st=='HEAT'?`${b.lo.toFixed(1)}°, ${b.wait?'waiting':b.ease?'evening out':'heating'} ${b.pw}%`:b.st=='SOAK'?`${b.lo.toFixed(1)}°, soak ${Math.ceil(b.soak)} s`:b.st=='TUNE'?`${b.lo.toFixed(1)}°, tuning ${b.pw?'on':'off'}`:b.st=='FAULT'?b.why.toLowerCase():`${b.lo.toFixed(1)}°, ${b.st=='COOLING'?'cooling':b.st.toLowerCase()}`,t=(s.n>1&&s.link&&b.master?'Master. ':'')+w;if(rows[u].textContent!=t)rows[u].textContent=t});
    draw(I);return I}
  err(0);put();x.room();fresh();layout();
  return{root,plot,s,x,info,busy,tick,start,tune,stop,cool,fresh,put,err,layout,paint,dirtySpots,moveSpot,wire,geo,X,MAT,COL,
    set:(o)=>{Object.assign(s,o);cool();layout()},ramp:r=>{const ok=!!x.ramp?.(r);if(ok)s.ramp=r;return ok},limits:(h,t)=>{const ok=!!x.limits(h,t);if(ok){s.hold=h;s.trip=t}return ok},untune:()=>{x.untune()},
    units:n=>{s.run=s.past=null;s.n=n;cool();layout()},view:()=>s.len<40?{t:V3(0,-20,10),d:V3(-.28,-1,.62),r:150+82*s.n}:{t:V3(-30*s.n,-70,0),d:V3(-.8,-1,.62),r:130+250*s.n}};
}
