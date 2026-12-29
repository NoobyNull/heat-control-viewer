// Panel and pad simulation, taken from the approved-for-review front panel mockup. No page code in here.
// 5x7 font, 5 column bytes per character, ASCII 32-95 (lower case is drawn as capitals)
const F='0000000000 00005F0000 0007000700 147F147F14 242A7F2A12 2313086462 3649552250 0005030000 001C224100 0041221C00 14083E0814 08083E0808 0050300000 0808080808 0060600000 2010080402 3E5149453E 00427F4000 4261514946 2141454B31 1814127F10 2745454539 3C4A494930 0171090503 3649494936 064949291E 0036360000 0056360000 0814224100 1414141414 0041221408 0201510906 324979413E 7E1111117E 7F49494936 3E41414122 7F4141221C 7F49494941 7F09090901 3E4149497A 7F0808087F 00417F4100 2040413F01 7F08142241 7F40404040 7F020C027F 7F0408107F 3E4141413E 7F09090906 3E4151215E 7F09192946 4649494931 01017F0101 3F4040403F 1F2040201F 3F4038403F 6314081463 0708700807 6151494543 007F414100 0204081020 0041417F00 0402010204 4040404040'.split(' ').map(h=>h.match(/../g).map(x=>parseInt(x,16)));
const DEG=[0,6,9,9,6];
const S={},base={ramp:0,n:4,gap:5,hold:93,min:90,max:100,soak:60,beep:40,oa:0,ob:0,oc:0,od:0,w:500,d:5};for(const k in base)S[k]=S[k+2]=base[k];Object.assign(S,{line:120,pad:115,amps:15,units:1,z2:false});const C=(z,k)=>S[k+(z.i?2:'')],AB='ABCD';
const NX=24,NY=16,DX=.0127,AMB=22,MAT={al:[167,2700,896],cu:[388,8940,385],br:[120,8530,375]};
const D={mat:'al',th:6.35,cx:.82,cy:.72,w:0,kind:'mass',pr:[[.14,.2],[.86,.2],[.14,.8],[.86,.8]]};
const at=(T,[u,v])=>{const x=Math.max(0,Math.min(NX-1.001,u*NX-.5)),y=Math.max(0,Math.min(NY-1.001,v*NY-.5)),i=x|0,j=y|0,a=x-i,b=y-j,q=j*NX+i;return (T[q]*(1-a)+T[q+1]*a)*(1-b)+(T[q+NX]*(1-a)+T[q+NX+1]*a)*b};
const PR0=D.pr.map(p=>[...p]),probe=z=>{z.p=(z.i?PR0:D.pr).map(p=>at(z.T,p))};
let cs=[];const setCs=()=>{const c=[];let n=0;for(let j=0;j<NY;j++)for(let i=0;i<NX;i++){const d=Math.hypot(i+.5-D.cx*NX,j+.5-D.cy*NY);c.push(d<=2?1:0);n+=d<=2}cs=c.map(v=>n&&D.w?v*(D.kind=='mass'?4:D.w/(90-AMB))/n:0)};setCs();
function plate(z,W,dt){const ms=D.kind=='mass'&&!z.i&&D.w>0,TC=ms?z.tc:AMB;let into=0;const [k,ro,c]=MAT[D.mat],t=D.th/1000,A=DX*DX,G=k*t,H=12*A,q=W/(NX*NY),m=dt/(ro*c*t*A),T=z.T,o=z.T2;
 for(let j=0,n=0;j<NY;j++)for(let i=0;i<NX;i++,n++){const a=T[n];const s=z.i?0:cs[n]*(a-TC);into+=s;let f=q-H*(a-AMB)-s;if(i)f+=G*(T[n-1]-a);if(i<NX-1)f+=G*(T[n+1]-a);if(j)f+=G*(T[n-NX]-a);if(j<NY-1)f+=G*(T[n+NX]-a);o[n]=a+f*m}
 z.T=o;z.T2=T;if(ms)z.tc+=into*dt/(D.w*406)}  // 406 J/K per lb of aluminum
const zone=i=>({i,st:'READY',T:new Float32Array(NX*NY).fill(23),tc:23,T2:new Float32Array(NX*NY),I:0,L:23,p:[23,23,23,23],soak:60,pw:0,hist:[],heat:0,ez:1});
const rd=z=>z.p.slice(0,z.n||C(z,'n')).map((t,i)=>t+(z.n?0:C(z,'o'+'abcd'[i]))),lo=z=>Math.min(...rd(z)),hi=z=>Math.max(...rd(z)),gap=z=>hi(z)-lo(z);
let Z=[zone(0),zone(1)],view=0,rev=false,scr='run',sel=0,ed=false,grp=0,speed=30,ang=0,beep=0,stop=false,stuck=false;
const g=(n,k,u,lo,hi,s,d,p)=>({n,k,u,lo,hi,s,d,p});
const zi=x=>[g('PROBES','n'+x,'',1,4,1,0),g('GAP LIMIT','gap'+x,'C',1,9.9,.1,1),g('TARGET','min'+x,'C',25,225,.1,1),g('HOLD AT','hold'+x,'C',30,225,.1,1),g('HIGH TRIP','max'+x,'C',35,230,.1,1),g('RAMP C/MIN','ramp'+x,'',0,50,.1,1),g('SOAK TIME','soak'+x,'S',0,3600,1,0),g('BEEP AT','beep'+x,'C',25,200,.1,1),...[...AB].map((c,i)=>g('OFFSET '+c,'o'+'abcd'[i]+x,'C',-20,20,.1,1,i+1)),g('PAD WATTS','w'+x,'W',5,5000,1,0),g('WATTS/IN2','d'+x,'',.1,50,.1,1)];
const lists=[zi(''),zi('2'),[g('LINE VOLTS','line','V',90,250,1,0),g('PAD VOLTS','pad','V',90,250,1,0),g('OUTLET AMPS','amps','A',1,30,.1,1),g('CHAINED UNITS','units','',1,4,1,0)]];
const list=i=>lists[i].filter(q=>!q.p||S[i?'n2':'n']>=q.p);
const top_=['BACK','ZONE 1 SETUP','ZONE 2 SETUP','ZONE 2','OUTLET AND LINK','AUTOTUNE'];
function pen(cv){const c=cv.getContext('2d');c.fillStyle='#050607';c.fillRect(0,0,128,64);let on='#d9f1ff',off='#050607',col=on;
 const p={inv:v=>col=v?off:on,box:(x,y,w,h)=>{c.fillStyle=col;c.fillRect(x|0,y|0,w|0,h|0)},
 glyph(G,x,y,k){G.forEach((b,i)=>{for(let r=0;r<7;r++)if(b>>r&1)p.box(x+i*k,y+r*k,k,k)})},
 w:(s,k=1)=>String(s).length*6*k-k,
 txt(s,x,y,k=1){for(const ch of String(s).toUpperCase()){p.glyph(ch=='°'?DEG:F[ch.charCodeAt(0)-32]||F[31],x,y,k);x+=6*k}},
 rt:(s,x,y,k=1)=>p.txt(s,x-p.w(s,k),y,k)};return p}
function tag(p,s,x,y){const w=p.w(s)+5;p.box(x-w,y,w,11);p.inv(1);p.txt(s,x-w+3,y+2);p.inv(0)}
const sub=(z)=>z.st=='TUNE'?'AT '+(C(z,'hold')-15).toFixed(0)+'°':z.st=='SOAK'?Math.ceil(z.soak)+'S LEFT':z.st=='HEAT'?z.pw+'% PWR':z.st=='COOLING'?'BEEP '+C(z,'beep').toFixed(0)+'°':'SET '+C(z,'min').toFixed(0)+'°';
const sh=z=>z.st=='TUNE'?z.pw+'%':z.st=='SOAK'?Math.ceil(z.soak)+'S':z.st=='HEAT'?z.pw+'%':'';
function render(cv,s){const p=pen(cv),z=s.Z;
 if(s.scr=='run'){
  if(s.two){[0,1].forEach(i=>{const y=i*28,q=z[i],P=rd(q),L=lo(q);p.txt(i+1,0,y+4);p.txt(L.toFixed(L>=100?0:1)+'°',9,y,2);tag(p,q.st=='COOLING'?'COOL':q.st,128,y);p.txt(sh(q),71,y+4);
    if(q.st=='FAULT')p.txt(q.why,9,y+17);else if(P.length>1){const w=P.some(t=>t>=99.5);p.txt(P.map((t,j)=>(w?'':AB[j])+t.toFixed(0)).join(' '),0,y+17);p.rt('GAP'+gap(q).toFixed(0),128,y+17)}if(!i)p.box(0,26,128,1)});
   p.txt(s.hint,0,57);return}
  const a=z[0],P=rd(a),L=lo(a),idle=a.st=='READY'||a.st=='DONE';if(a.st=='FAULT'){p.box(0,0,128,13);p.inv(1);p.txt('FAULT  HEATER OFF',4,3);p.inv(0);p.txt(a.why,0,21,2);p.txt(a.more,0,42);p.txt('PRESS TO RESET',0,57);return}
  const T=L.toFixed(L>=100?0:1);p.txt(T,0,1,3);p.glyph(DEG,T.length*18,1,2);tag(p,a.st=='COOLING'?'COOL':a.st,128,0);p.rt(sub(a),128,15);
  if(P.length>1&&(idle||!s.view)){const cw=P.indexOf(L);P.forEach((t,j)=>{const x=j*32;p.inv(0);if(j==cw)p.box(x,27,31,22);p.inv(j==cw);p.txt(AB[j],x+13,30);const q=t.toFixed(1);p.txt(q,x+Math.round((31-p.w(q))/2),40)});p.inv(0);
   if(idle)p.txt(a.st=='DONE'?'DONE. PRESS TO RESET':'PRESS TO START',0,56);else{p.txt('GAP '+gap(a).toFixed(1)+'°',0,56);p.rt(a.ez<1&&a.st!='COOLING'?'EASING POWER':'LIMIT '+C(a,'gap').toFixed(1)+'°',128,56)}return}
  if(idle){p.box(0,30,128,1);p.txt(a.st=='DONE'?'CYCLE COMPLETE':'PRESS TO START',0,38);p.txt(a.st=='DONE'?'PRESS TO RESET':'HOLD FOR MENU',0,51);return}
  const top=30,h=33,y=t=>top+h-Math.max(0,Math.min(1,(t-20)/90))*h;
  for(let x=0;x<128;x+=4)p.box(x,y(C(a,'min')),2,1);
  a.hist.slice(-128).forEach((t,x)=>p.box(x,y(t),1,2));
 }else{const L=s.scr=='top'?top_.map((n,i)=>[n,i==3?(s.two?'ON':'OFF'):i==0?'':'>']):[['BACK','']].concat(list(s.grp).map(i=>[i.n,S[i.k].toFixed(i.d)+i.u]));
  const f=Math.max(0,Math.min(s.sel-2,L.length-5));
  L.slice(f,f+5).forEach((r,i)=>{const y=i*13,me=f+i==s.sel;if(me&&!s.ed)p.box(0,y,124,12);p.inv(me&&!s.ed);p.txt(r[0],3,y+3);
   if(me&&s.ed){const w=p.w(r[1])+6;p.box(124-w,y,w,12);p.inv(1)}p.rt(r[1],121,y+3);p.inv(0)});
  p.box(126,Math.round(f/L.length*64),2,Math.ceil(5/L.length*64))}}
const live=()=>Z.slice(0,S.z2?2:1),hot=()=>live().some(z=>z.st=='HEAT'||z.st=='SOAK'||z.st=='TUNE');
// Relay auto-tune, as in the firmware: full on and off around 15C under the hold, then gains from the swing and its period.
function tuneStep(z,dt){const T=z.tn,L=lo(z),t=C(z,'hold')-15,cap=100*Math.min(1,(S.pad/S.line)**2);T.t+=dt;T.hi=Math.max(T.hi,L);T.lo=Math.min(T.lo,L);
 if(T.on&&L>t+.5)T.on=false;else if(!T.on&&L<t-.5){T.on=true;if(T.x&&++T.n>1){T.a+=(T.hi-T.lo)/2;T.p+=T.t-T.x}T.x=T.t;T.hi=-1e9;T.lo=1e9;
  if(T.n>=4){const p=T.p/3,k=.2*4*(cap/2)/(Math.PI*T.a/3);S['g'+(z.i?2:'')]=[k,k/(p*2.2),k*p/6.3];z.st='COOLING';z.pw=0;return}}
 z.pw=T.on?Math.round(cap):0;if(T.t>7200)Object.assign(z,{st:'FAULT',why:'TUNE FAILED',more:'NO STEADY SWING',pw:0})}
function tune(){if(stop||rev||!live().every(z=>z.st=='READY'))return;scr='run';view=1;live().forEach(z=>Object.assign(z,{st:'TUNE',hist:[],tn:{on:true,t:0,x:0,n:0,a:0,p:0,hi:-1e9,lo:1e9}}))}
function tick(dt){for(const z of live()){
  const b=z.st=='HEAT'||z.st=='SOAK',N=C(z,'n'),G=C(z,'gap'),M=C(z,'min'),X=C(z,'max'),lim=v=>Math.max(0,Math.min(1,v));
  if(z.st=='TUNE')tuneStep(z,dt);else if(b){const L=lo(z);z.ez=N>1?Math.min(lim((1.2-gap(z)/G)/.4),lim((X-1-hi(z))/2)):1;const rp=C(z,'ramp'),H0=C(z,'hold');let rr=0;z.rf??=rp>0?Math.min(L,H0):H0;if(rp>0&&z.rf<H0){if(z.rf-L<=3)rr=rp/60;z.rf=Math.min(H0,z.rf+rr*dt)}else z.rf=H0;const e=z.rf-L,cap=100*Math.min(1,(S.pad/S.line)**2)*z.ez,sl=(L-z.L)/dt;z.L=L;z.sl=(z.sl||0)+(sl-(z.sl||0))*Math.min(1,dt/3);const K=S['g'+(z.i?2:'')]||[8,.05,90],pd=e*K[0]-(z.sl-rr)*K[2];if(!((pd+z.I>=cap&&e>0)||(pd+z.I<=0&&e<0)))z.I=Math.max(0,Math.min(92,z.I+e*K[1]*(rr?5:1)*dt));z.pw=Math.round(Math.max(0,Math.min(cap,pd+z.I)));if(stuck)z.pw=100;
   if(z.ez>=1||L>=z.sc+1||(z.st=='SOAK'&&L>=M)){z.sc=L;z.sT=0}else z.sT+=dt}else{z.pw=0;z.ez=1;z.rf=null;z.I=0;z.sl=0;z.L=lo(z)}
  z.heat+=(z.pw/100*C(z,'w')*(S.line/S.pad)**2-z.heat)*Math.min(1,dt/10);plate(z,z.heat,dt);probe(z);
  const L=lo(z),H=hi(z),nm=t=>(z.i+1)+AB[rd(z).indexOf(t)];
  if(z.st=='HEAT'&&L>=M){z.st='SOAK';z.soak=C(z,'soak')}
  else if(z.st=='SOAK'){z.soak=L<M?C(z,'soak'):z.soak-dt;if(z.soak<=0)z.st='COOLING'}
  else if(z.st=='COOLING'&&H<=C(z,'beep')){z.st='DONE';beep=performance.now()+2500}
  if(H>X&&(b||z.st=='TUNE'))Object.assign(z,{st:'FAULT',why:'TOO HOT',more:'PROBE '+nm(H)+' OVER '+X.toFixed(0)+'°C'}),z.pw=0,stuck=false;
  else if(b&&z.sT>900)Object.assign(z,{st:'FAULT',why:'UNBALANCED',more:nm(L)+' COLD, GAP '+gap(z).toFixed(1)+'°C',pw:0});
  z.acc=(z.acc||0)+dt;while(z.acc>5){z.acc-=5;if(z.st!='READY'&&z.st!='DONE')z.hist.push(lo(z))}}}
const over=()=>(S.w+(S.z2?S.w2:0))/S.pad*S.line/S.pad>S.amps;
function hit(){stop=!stop;stuck=false;if(stop){scr='run';ed=false;live().forEach(z=>Object.assign(z,{st:'FAULT',why:'STOPPED',more:'TWIST RED BUTTON',pw:0}))}}
const swap=()=>live().forEach(z=>Object.assign(z,{st:'FAULT',why:'REVERSED',more:'LINE/NEUTRAL SWAPPED',pw:0}));
function press(){if(stop)return;if(scr=='run'&&rev){swap();return}if(scr=='run'){if(hot())Z.forEach(z=>{if(/HEAT|SOAK|TUNE/.test(z.st))z.st='COOLING'});
   else if(live().some(z=>z.st!='READY'))live().forEach(z=>Object.assign(z,{st:'READY',hist:[]}));
   else if(S.units>1)live().forEach(z=>Object.assign(z,{st:'FAULT',why:'UNIT MISSING',more:'FOUND 1 OF '+S.units+' UNITS',pw:0}));
   else live().forEach(z=>Object.assign(z,{st:'HEAT',hist:[],soak:C(z,'soak'),sc:lo(z),sT:0}))}
 else if(scr=='top'){if(!sel)scr='run';else if(sel==3){S.z2=!S.z2;Z[1]=zone(1)}else if(sel==5)tune();else if(sel<5){grp=sel==4?2:sel-1;scr='list';sel=0}}
 else if(ed)ed=false;else if(!sel){scr='top';sel=grp==2?4:grp+1}else ed=true}
function hold(){if(stop)return;if(scr!='run'){scr='run';ed=false}else if(live().every(z=>z.st=='READY')){scr='top';sel=0}}
function turn(n){ang+=n*18;if(scr=='run'){view=n>0?1:0;return}
 if(ed){const i=list(grp)[sel-1];const x=i.k.endsWith('2')?'2':'';let a=i.lo,b=i.hi;if(i.k=='max'+x)a=Math.max(a,S['hold'+x]+1);if(i.k=='hold'+x){a=Math.max(a,S['min'+x]);b=Math.min(b,S['max'+x]-1)}if(i.k=='min'+x)b=Math.min(b,S['hold'+x]);S[i.k]=+Math.max(a,Math.min(b,S[i.k]+n*i.s)).toFixed(1)}
 else sel=Math.max(0,Math.min((scr=='top'?top_.length:list(grp).length+1)-1,sel+n))}

export const AB_=AB;
export {S,C,NX,NY,AMB,D,at,PR0,probe,setCs,rd,lo,hi,gap,render,live,hot,tick,over,hit,swap,press,hold,turn,tune};
export const st={get Z(){return Z},get scr(){return scr},get sel(){return sel},get ed(){return ed},get grp(){return grp},get view(){return view},get ang(){return ang},get stop(){return stop},get stuck(){return stuck},get rev(){return rev},
 set stuck(v){stuck=v},set rev(v){rev=v},set scr(v){scr=v;ed=false}};
export const screen=()=>({Z,scr,sel,ed,grp,two:S.z2,view,hint:hot()?'PRESS TO STOP':live().every(z=>z.st=='READY')?'PRESS TO START':'PRESS TO RESET'});
export function reset(){for(const k in base)S[k]=S[k+2]=base[k];S.g=S.g2=null;S.units=1;S.z2=false;stop=stuck=rev=ed=false;scr='run';view=0;Z=[zone(0),zone(1)];D.pr=PR0.map(p=>[...p]);D.cx=.82;D.cy=.72;D.w=0;D.kind='mass';D.mat='al';D.th=6.35;setCs()}

// Panel light codes, the same table as lib/control/lights.cpp (the page test compares them): color, second color, beat.
export const CODES=[['Starting up',0xffffff,0,1],['Ready',0x00ff00,0,0],['Heating',0xff5a00,0,0],['Waiting for a cold spot or another unit',0xff5a00,0,1],['Soaking',0xaa00ff,0,0],['Auto-tuning',0xaa00ff,0,1],['Cooling',0x003cff,0,0],['Done, safe to handle',0x00ff00,0,1],['STOP is pressed',0xff0000,0,0],['Fault on this unit',0xff0000,0,2],['Stopped by another unit, or one is missing',0xff0000,0,3],['Line and neutral reversed',0xff0000,0x003cff,4],
 ['Outlet not in use',0,0,0],['Outlet off and cool',0x00ff00,0,0],['Outlet has power',0xff0000,0,0],['Outlet off, pad still hot',0xff5a00,0,0],['Outlet live when it should be off',0xff0000,0,2]];
export const BEAT=['solid','slow flash','fast flash','double flash','alternating'];
export const light=(c,ms)=>{const[,a,b,k]=CODES[c],t=ms%1000;return(k==0||(k==1&&t<500)||(k==2&&t%250<125)||(k==3&&(t<120||(t>=240&&t<360)))||(k==4&&t%500<250))?a:b};
export const outletCode=(used,cmd,live,hot)=>live&&!cmd?16:!used?12:live?14:hot>50?15:13;
export const unitCode=(zs,o={})=>{const has=s=>zs.some(z=>z.st==s),f=zs.find(z=>z.st=='FAULT');return o.stop?8:o.rev?11:f?(/OTHER|LINK|MISSING/.test(f.why)?10:9):has('TUNE')?5:has('HEAT')?(zs.some(z=>z.st=='HEAT'&&(z.wait||z.ease||z.ez<1))?3:2):has('SOAK')?4:has('COOLING')?6:has('DONE')?7:1};
