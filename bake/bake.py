"""Packs the enclosure and board into model.dat + scene.json (the seamer2-viewer format: byte-split uint16 deltas, gzip)."""
import sys; sys.path.insert(0,'/tmp/enc'); DST=sys.argv[1]; sys.argv=['x','/dev/null']
import numpy as np, json, gzip, math, re
from enclosure import *
src=open('/tmp/m3/r3.py').read(); a=src.index('from OCP'); b=src.index("ren=vtk.vtkRenderer()")
import vtk
code=src[a:b].replace('.toVtkPolyData(.08,.35,True)',''); ns=dict(cq=cq,vtk=vtk); exec("import json\n"+code,ns); load=ns['load']
own={'IRM':(.07,.07,.075),'T9AS':(.09,.09,.1),'Fuse':(.06,.06,.06),'R05P':(.06,.06,.06),'ESP32-S3-Dev':(.05,.05,.055),'BTA41':(.1,.1,.1)}
AS=['Heater controller','Box','Front panel','Right side, probes and link','Air channel and cooling','120V wiring','Board, 120V side','Board, low voltage side','Board, all small parts','Low-voltage wiring']
protos=[];bodies=[];data=[];parts=[]
def mesh(sh,tol,ang):
    v,t=sh.tessellate(tol,ang); V=np.array([[p.x,p.y,p.z] for p in v]); T=np.array(t)
    k=np.round(V,3); u,inv=np.unique(k,axis=0,return_inverse=True); T=inv.reshape(-1)[T]; T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]
    # order vertices by first use so the index deltas stay small
    _,first=np.unique(T.reshape(-1),return_index=True); order=T.reshape(-1)[np.sort(first)]; re_=np.zeros(len(u),int); re_[order]=np.arange(len(order)); return u[order],re_[T]
def proto(sh,tol=.12,ang=.45,t=0,vt=None):
    V,T=vt or mesh(sh,tol,ang); assert len(V)<65535,len(V)
    lo=V.min(0); sc=np.maximum(V.max(0)-lo,1e-6); q=np.round((V-lo)/sc*65535).astype(np.int64)
    protos.append(dict(v=len(V),f=len(T),lo=[round(float(x),4) for x in lo],sc=[round(float(x),4) for x in sc],**({'t':t} if t else {}))); data.append((q,T)); return len(protos)-1
def tube(e,d,K=14):                 # light round wire mesh along a spline: far fewer triangles than the swept solid
    N=max(8,min(48,int(e.Length()/4))); u=np.linspace(0,1,N); C=np.array([p.toTuple() for p in e.positions(u)]); G=np.array([p.toTuple() for p in e.tangents(u)])
    n=np.cross(G[0],[0,0,1] if abs(G[0][2])<.9 else [1,0,0]); R=[]
    for g in G: n=n-g*(n@g); n/=np.linalg.norm(n); m=np.cross(g,n); a=np.arange(K)*2*np.pi/K; R.append(np.outer(np.cos(a),n)+np.outer(np.sin(a),m))
    V=np.concatenate([(C[:,None]+np.array(R)*d/2).reshape(-1,3),C[[0,-1]]]); T=[]
    for i in range(N-1):
        for k in range(K): a,b=i*K+k,i*K+(k+1)%K; T+=[(a,b,b+K),(a,b+K,a+K)]
    for k in range(K): T+=[(N*K,(k+1)%K,k),(N*K+1,(N-1)*K+k,(N-1)*K+(k+1)%K)]
    return V,np.array(T)
RUN={n:(e,d) for n,e,d in LV}
I=[1,0,0,0,1,0,0,0,1,0,0,0]
def part(n,a,s=''): parts.append(dict(n=n,a=a,**({'s':s} if s else {}))); return len(parts)-1
def body(pt,p,c,m=I,k=None): bodies.append(dict(q=pt,c=[round(x,3) for x in c],p=p,m=[round(x,5) for x in m],**({'k':k} if k else {})))
SPEC={'link cable from previous box':'CAN pair and ground to J30, three stop-loop wires to J36','link cable to next box':'CAN pair and ground from J31, three stop-loop wires from J36','cutoff cable':'To an over-temperature contact at the heater. In series with the heatsink switch on J3','display plug J8':'7 wires, plugs on','knob plug J9':'5 wires, plugs on','lights plug J10':'3 wires: 5V, data, ground. Needs the pending board change on J10','outlet light zone 1':'RGB, 8 mm panel hole. Red: outlet has power. Orange: off but hot. Green: off','outlet light zone 2':'RGB, 8 mm panel hole. Dark when zone 2 is not used','unit status light':'RGB, 8 mm panel hole. Color and flash pattern give the unit status','box body':'Integra H121206S, 12 x 12 x 6 in polycarbonate, UL94-5VA','box cover':'Lift-off cover','outlet cover, plastic':'Duplex cover, 4.5 x 2.75 in','outlet body':'15A duplex, tabs split so each half is its own zone','display module':'2.42 in OLED, 128 x 64, SSD1309','STOP button':'40 mm mushroom, twist to release','STOP contacts 2NC':'Two normally closed contacts: this box, and the loop through every box','heatsink, fins sideways':'88 x 35 mm profile, 75 mm long. Fins run side to side in the air channel','aluminum block':'75 x 25 x 31 mm, carries heat from both triacs to the heatsink','insulating pad':'Electrical insulation behind both triacs','heatsink thermal switch NC':'Opens the relay circuit if the heatsink overheats, for example with a dead fan','air channel':'Closed polycarbonate channel. Room air never mixes with the electronics','mains cord grip':'14 AWG three-wire feed','ground bar':'Feed ground, outlet, heatsink and board earth','mounting panel PVC':'3/16 in PVC'}
def asm(n,g):
    if g in('box','lid') or 'panel PVC' in n or 'standoff' in n or 'screw' in n: return 1
    if g=='duct' or any(k in n for k in('heatsink','aluminum block','insulating')): return 4
    if g=='wire' or 'ground bar' in n or 'mains cord' in n: return 5
    if 'J17' in n: return 5
    if g=='lv': return 9
    if g=='tc' or 'jack' in n or 'gland' in n: return 3
    return 2
KEY={'display glass':'glass','knob, plastic':'knob','knob mark':'knob','STOP button':'stop','air channel':'duct'}
for n,s,c,g in S:
    m=re.match(r'probe lead (1[A-D])',n)
    if m: continue                                  # the page draws these to the movable probe tips
    sh=cq.Compound.makeCompound(s.vals()); t=1 if g=='duct' and 'channel' in n else 0
    k=KEY.get(n) or ('lid' if g=='lid' else 'shell' if n=='box body' else 'out'+n[-1] if n.startswith('outlet light') else 'unit' if n=='unit status light' else 'rot'+n[4] if n.startswith('fan') and 'rotor' in n else None)
    nm=re.sub(r' \d+$','',n) if any(x in n for x in('screw','standoff')) else n
    nm=nm[0].upper()+nm[1:]; pt=part(nm,asm(n,g),SPEC.get(n,''))
    fine=g in('wire','tc','lv') or 'knob' in n or 'STOP' in n
    body(pt,proto(sh,.06 if fine else .12,.25 if fine else .45,t,tube(*RUN[n]) if n in RUN else None),c,I,k)
body(part('Circuit board, Rev A',7,'7.68 x 4.88 in, 2 layers, 2 oz copper'),proto(pcb.val()),(.04,.24,.12),I,'pcb')
BOM={}
import csv
for r in csv.DictReader(open('/tmp/v6/fab/heater-controller-bom.csv')):
    for ref in r['Refs'].split(): BOM[ref]=(r['Value'],r['Part number or spec'])
C={}; small=re.compile(r'^(R|C|D|L|FB|Q[1-4]$)')
for ref,f,_,p in BP:
    if f not in C:
        C[f]=[(k,proto(cq.Compound.makeCompound(v),.1,.5)) for k,v in load(f).items()]
    th=math.radians(p['rot']+180); c,s=round(math.cos(th),6),round(math.sin(th),6)
    m=[c,-s,0,s,c,0,0,0,1,X0-p['x'],Y0+p['y'],ZB]
    v,mp=BOM.get(ref,('','')); hv=p['x']>112 or ref in('PS1',)
    big=not small.match(ref) or ref in('C1',)
    pt=part(f'{ref} {v}'.strip(),(6 if hv else 7) if big else 8,mp if mp!=v else '')
    k0=next((x for k,x in own.items() if k in f),None)
    for k,pr in C[f]: body(pt,pr,k0 or tuple(x**(1/2.2) for x in k),m)
pos=[];idx=[]
for q,T in data:
    d=np.diff(q,axis=0,prepend=np.zeros((1,3),int))&65535; pos.append(d.T.reshape(-1)); idx.append((np.diff(T.reshape(-1),prepend=0)&65535))
raw=np.concatenate(pos+idx).astype(np.uint16) if 0 else None
# stream: all positions, then all indices (decode order)
st=np.concatenate([*pos,*idx]).astype(np.uint16); by=np.concatenate([(st&255).astype(np.uint8),(st>>8).astype(np.uint8)]).tobytes()
open(DST+'/model.dat','wb').write(gzip.compress(by,9,mtime=0))
json.dump(dict(asms=AS,protos=protos,parts=parts,bodies=bodies,lo=[0,0,0],hi=[W,D,H],geo=dict(oled=OLED,knob=KN,stop=ST,fans=[[W-t-14,YF,39],[W-t-14,YF,81]],duct=[t,W-t,YB,D-t,ZD[0],ZD[1]],jacks=JK,board=[X0,Y0,ZB],outlet=OUT)),open(DST+'/scene.json','w'),separators=(',',':'))
print(len(protos),'meshes',len(bodies),'bodies',len(parts),'parts',sum(p['f'] for p in protos),'tris')
