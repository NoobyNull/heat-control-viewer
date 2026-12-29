"""Heater controller enclosure layout. mm. x right, y back, z up, seen from the front. Origin: box outer front-left-bottom.
Box: Integra 12x12x6 in, screw cover, nominal size taken as the OUTSIDE size (worst case), 0.18 in wall."""
import cadquery as cq, json, math, sys, collections
R='/tmp/v6/'
W,D,H,t=304.8,304.8,152.4,4.57; LID=127.0
X0,Y0,ZB=254.0,110.0,29.0            # board: x=X0-kx, y=Y0+ky, top face at ZB
box=lambda x0,x1,y0,y1,z0,z1: cq.Workplane('XY').box(x1-x0,y1-y0,z1-z0,centered=False).translate((x0,y0,z0))
def cyl(ax,p,d,l):                 # axis: 'y' runs +y, 'x' runs +x, 'z' runs +z from p
    n={'x':(1,0,0),'y':(0,1,0),'z':(0,0,1)}[ax]; return cq.Workplane(cq.Plane(origin=p,normal=n)).circle(d/2).extrude(l)
S=[]                               # name, shape, rgb, alpha group
add=lambda n,s,c,g='in': S.append((n,s,c,g))
shell=box(0,W,0,D,0,H).edges('|Z').fillet(8).cut(box(t,W-t,t,D-t,t,H-t))
OUT=(76,57); LAMP=[(48,106),(92,106)]; GRN=[(64,106),(108,106)]; OLED=(180,88); KN=(180,36); ST=(252,62)
SX=98.5; SZ=(16,104); BK=(SX-37.5,SX+37.5,36,61); YB=262.2; YD=260.2; ZD=(12,108); TC=[(y,z) for z in(55,82) for y in(110,140,170,200)]
cuts=[box(OUT[0]-36,OUT[0]+36,-1,t+1,OUT[1]-17,OUT[1]+17), box(OLED[0]-28.5,OLED[0]+28.5,-1,t+1,OLED[1]-15,OLED[1]+15), cyl('y',(KN[0],-1,KN[1]),9,t+2), cyl('y',(ST[0],-1,ST[1]),22.3,t+2)]
cuts+=[cyl('y',(x,-1,z),8,t+2) for x,z in LAMP+GRN]+[box(W-t-1,W+1,y-8.4,y+8.4,z-4.1,z+4.1) for y,z in TC]
cuts+=[cyl('x',(-1,236,42),22,t+2), cyl('x',(W-t-1,50,60),12.5,t+2)]+[cyl('x',(W-t-1,234,z),15.5,t+2) for z in(48,80)]
SL=[(YD+6+k*7.6,z) for k in range(5) for z in(38,82)]            # 4 mm air slots, both ends
cuts+=[box(xx-1,xx+t+2,y-2,y+2,z-17,z+17) for xx in(0,W-t) for y,z in SL]
for c in cuts: shell=shell.cut(c)
body=shell.intersect(box(-1,W+1,-1,D+1,-1,LID)); lid=shell.intersect(box(-1,W+1,-1,D+1,LID,H+1))
GRY=(.62,.64,.66); BLK=(.05,.05,.06); WHT=(.92,.92,.9); ALU=(.72,.74,.77); BRS=(.75,.6,.25)
add('box body',body,GRY,'box'); add('box cover',lid,(.66,.68,.7),'lid')
for i,(x,y) in enumerate([(14,14),(W-14,14),(14,D-14),(W-14,D-14)]): add(f'cover screw {i}',cyl('z',(x,y,H-.5),8,2),(.3,.3,.32),'lid')
add('mounting panel PVC',box(20,W-20,22,YD-3,10.6,15.4),(.88,.88,.86))
for i,(kx,ky) in enumerate([(4,4),(191,4),(4,120),(191,120),(46,42),(150,82.3)]): add(f'standoff {i}',cyl('z',(X0-kx,Y0+ky,15.4),7,12),WHT)
# front
def plate(cx,cz):
    p=box(cx-57.15,cx+57.15,-5,0,cz-34.9,cz+34.9).edges('|Y').fillet(3)
    for s in(-1,1): p=p.cut(cyl('y',(cx+s*19.4,-6,cz),29,8))
    return p
add('outlet cover, plastic',plate(*OUT),WHT)
for s,n in((-1,'zone 1'),(1,'zone 2')):
    f=cyl('y',(OUT[0]+s*19.4,-6,OUT[1]),28,9)
    for dz,w in((6.3,8),(-6.3,6.4)): f=f.cut(box(OUT[0]+s*19.4-w/2+2*1,OUT[0]+s*19.4+w/2+2,-7,2,OUT[1]+dz-.9,OUT[1]+dz+.9))
    f=f.cut(cyl('y',(OUT[0]+s*19.4-8.5,-7,OUT[1]),4.8,9)); add('outlet half '+n,f,(.85,.84,.8))
add('outlet body',box(OUT[0]-34,OUT[0]+34,3.2,33,OUT[1]-16.5,OUT[1]+16.5),(.8,.78,.72))
for i,(x,z) in enumerate(LAMP): add(f'red lamp 120V zone {i+1}',cyl('y',(x,-4,z),10,4).edges('<Y').fillet(1.5).union(cyl('y',(x,0,z),7.8,26)),(.85,.05,.05))
for i,(x,z) in enumerate(GRN): add(f'green lamp zone {i+1}',cyl('y',(x,-4,z),10,4).edges('<Y').fillet(1.5).union(cyl('y',(x,0,z),7.8,20)),(.05,.65,.2))
add('display bezel, plastic',box(OLED[0]-36,OLED[0]+36,-2.5,0,OLED[1]-24,OLED[1]+24).edges('|Y').fillet(3).cut(box(OLED[0]-28.5,OLED[0]+28.5,-3,1,OLED[1]-15,OLED[1]+15)),BLK)
add('display glass',box(OLED[0]-28.4,OLED[0]+28.4,-1,1.2,OLED[1]-14.9,OLED[1]+14.9),(.02,.05,.12))
add('display module',box(OLED[0]-30.75,OLED[0]+30.75,t,t+6,OLED[1]-19.75,OLED[1]+19.75),(.03,.12,.35))
add('knob, plastic',cyl('y',(KN[0],-17,KN[1]),24,16).edges('<Y').fillet(1.5),BLK); add('knob mark',box(KN[0]-.7,KN[0]+.7,-17.3,-16.5,KN[1]+3,KN[1]+10),WHT); add('encoder',box(KN[0]-6.5,KN[0]+6.5,t,t+7,KN[1]-6.5,KN[1]+6.5).union(cyl('y',(KN[0],-1,KN[1]),7,8)),ALU)
add('STOP label',cyl('y',(ST[0],-1.5,ST[1]),60,1.5),(.95,.78,.05)); add('STOP button',cyl('y',(ST[0],-30,ST[1]),40,13).edges('<Y').fillet(4).union(cyl('y',(ST[0],-17,ST[1]),28,16)),(.82,.04,.04))
add('STOP contacts 2NC',box(ST[0]-20,ST[0]+20,t,52,ST[1]-21.5,ST[1]+21.5),(.12,.13,.14))
# right side
for i,(y,z) in enumerate(TC): add(f'type K jack {i+1}',box(W,W+2.5,y-10.5,y+10.5,z-6,z+6).union(box(W-16,W,y-8.2,y+8.2,z-3.9,z+3.9)).cut(box(W-1,W+3,y-5,y-2.6,z-1,z+1)).cut(box(W-1,W+3,y+2.2,y+5.4,z-1,z+1)),(.93,.78,.08))
def gland(side,y,z,d):
    g=cyl('x',(W,y,z),d*1.35,18).cut(cyl('x',(W-1,y,z),d*.55,22)).union(cyl('x',(W-t-7,y,z),d*1.3,7).cut(cyl('x',(W-t-8,y,z),d*.55,9)))
    return g if side=='R' else g.mirror('YZ',(W/2,0,0))
add('mains cord grip',gland('L',236,42,21),BLK); add('link gland in',gland('R',234,48,15),BLK); add('link gland out',gland('R',234,80,15),BLK); add('cutoff gland',gland('R',50,60,12),BLK)
# heatsink inside: Fischer SK 08 profile (88 x 35), 75 long, fins running side to side
b=box(SX-37.5,SX+37.5,YB,YB+7,*SZ)
for i in range(11): b=b.union(box(SX-37.5,SX+37.5,YB+7,YB+35,SZ[0]+i*8.6,SZ[0]+2+i*8.6))
add('heatsink, fins sideways',b,(.2,.21,.23)); ty=Y0+121.1
add('aluminum block',box(BK[0],BK[1],ty+.5,YB,BK[2],BK[3]),ALU); add('insulating pad',box(BK[0]+4,BK[1]-4,ty,ty+.5,BK[2],BK[3]),(.85,.45,.55))
add('heatsink thermal switch NC',cyl('y',(SX,YB-7,85),16,7).union(box(SX-12,SX+12,YB-1.5,YB,81,89)),(.55,.3,.12))
# air channel, polycarbonate sheet; the heatsink base closes the opening in its front wall
duct=box(t,W-t,YD,YB,*ZD).cut(box(SX-37.5,SX+37.5,YD-1,YB+1,SZ[0],SZ[1])).union(box(t,W-t,YB,D-t,ZD[0]-2,ZD[0])).union(box(t,W-t,YB,D-t,ZD[1],ZD[1]+2)).union(box(t,W-t,YD,YB,ZD[0]-2,ZD[0])).union(box(t,W-t,YD,YB,ZD[1],ZD[1]+2))
add('air channel',duct,(.55,.75,.95),'duct')
YF=(YB+D-t)/2-1
for i,z in enumerate((39,81)):
    f=box(W-t-24,W-t-4,YF-18,YF+18,z-20,z+20).cut(cyl('x',(W-t-25,YF,z),34,22))
    ro=cyl('x',(W-t-22,YF,z),15,16)
    for k in range(7): ro=ro.union(box(W-t-16,W-t-14.6,YF-1.6,YF+1.6,z,z+17).rotate((0,YF,z),(1,YF,z),k*360/7))
    add(f'fan {i+1}, 40 x 40 x 20',f,(.1,.1,.11),'duct'); add(f'fan {i+1} rotor',ro,(.2,.2,.22),'duct')
add('ground bar',box(t,t+9,120,175,24,36),BRS)
# 120V wires, 14 AWG (4 mm over insulation) as smooth paths
lug=lambda ky:(X0-187,Y0+ky,ZB+6)
def wire(n,pts,c):
    p=cq.Workplane('XY').spline([cq.Vector(*q) for q in pts]); d=cq.Vector(*pts[1])-cq.Vector(*pts[0])
    add(n,cq.Workplane(cq.Plane(origin=pts[0],normal=(d.x,d.y,d.z))).circle(2).sweep(p,isFrenet=True),c,'wire')
HOT,NEU,GRD=(.08,.08,.08),(.95,.95,.95),(.1,.55,.2)
wire('L in',[(-40,239,42),(14,239,42),(34,215,48),(44,170,50),lug(36)],HOT); wire('N in',[(-40,233,42),(14,233,42),(27,205,56),(36,150,54),lug(20)],NEU); wire('ground in',[(-40,236,38),(13,236,37),(20,210,34),(11,173,32)],GRD)
wire('hot zone 1',[lug(73),(50,160,58),(44,100,64),(52,60,60),(58,33,52)],HOT); wire('hot zone 2',[lug(106),(38,170,66),(34,105,72),(70,62,64),(92,33,52)],(.7,.08,.08))
wire('neutral zone 1',[lug(57),(46,135,52),(38,95,50),(40,60,60),(58,33,64)],NEU); wire('neutral zone 2',[lug(90),(32,160,60),(26,100,66),(56,66,76),(92,33,64)],NEU)
# thermocouples: zone 1 on the four front jacks, zone 2 on the four back jacks. Type K extension wire, yellow +, red -
YEL,RED=(.95,.8,.05),(.85,.08,.08)
def lead(n,pts,c,d,g='tc'):
    v=cq.Vector(*pts[1])-cq.Vector(*pts[0]); p=cq.Workplane('XY').spline([cq.Vector(*q) for q in pts])
    add(n,cq.Workplane(cq.Plane(origin=pts[0],normal=(v.x,v.y,v.z))).circle(d/2).sweep(p,isFrenet=True),c,g)
JK=[(y,z) for y in(110,140,170,200) for z in(82,55)]; NM=['1A','1B','1C','1D','2A','2B','2C','2D']
for i,((y,z),n) in enumerate(zip(JK,NM)):
    ky=19.5+12.7*i
    for s,c,dy,jy in(('+',YEL,0,-4),('-',RED,5.08,4)):
        ty2=Y0+ky+dy; e=(X0-5,ty2,ZB+5.5); lead(f'TC {n} {s}',[e,(X0+5,ty2,ZB+5.5),(X0+17,(ty2*2+y+jy)/3,ZB+8+(z-ZB)*.25),(W-23,y+jy*.9,z-2),(W-15,y+jy*.7,z)],c,1.7)
    add(f'plug {n}',box(W+2.6,W+24,y-8,y+8,z-4,z+4).edges('|X').fillet(1.5),YEL,'tc')
    k=(i%2)*2-1; lead(f'probe lead {n}',[(W+23,y,z),(W+34,y,z-1),(W+52,y+3,z*.55),(W+72,y+5,4+z*.08),(W+95,y+6,3+z*.05)],(.45,.28,.12),3)
# board parts
P=json.load(open('/tmp/m3/p.json')); cache={}; BP=[]
for p in P:
    for m in p['models']:
        if 'Heatsink' in m['f']: continue
        if m['f'] not in cache: cache[m['f']]=cq.Compound.makeCompound(cq.importers.importStep(R+m['f']).solids().vals())
        BP.append((p['ref'],m['f'],cache[m['f']].rotate(cq.Vector(0,0,0),cq.Vector(0,0,1),p['rot']+180).translate(cq.Vector(X0-p['x'],Y0+p['y'],ZB)),p))
pcb=box(X0-195,X0,Y0,Y0+124,ZB-1.6,ZB)
if __name__=='__main__':
    import itertools
    A=[(n,s.val() if len(s.vals())==1 else cq.Compound.makeCompound(s.vals()),g) for n,s,c,g in S]+[(r,s,'pcb') for r,f,s,p in BP]+[('pcb',pcb.val(),'pcb')]
    A=[(n,s,g,s.BoundingBox()) for n,s,g in A]; hits=[]; near=[]
    for (n,s,g,b),(m,u,h,d) in itertools.combinations(A,2):
        if g==h=='pcb' or 'wire' in(g,h): continue
        if g==h=='tc' or {g,h}=={'tc','wire'}: continue
        gap=max(b.xmin-d.xmax,d.xmin-b.xmax,b.ymin-d.ymax,d.ymin-b.ymax,b.zmin-d.zmax,d.zmin-b.zmax)
        if gap>(0 if 'tc' in(g,h) else 12): continue
        q=s.distance(u)
        if q<1e-4:
            v=s.intersect(u).Volume()
            if v>.5: hits.append((n,m,round(v,1)))
        elif q<10 and 'pcb' in(g,h): near.append((round(q,1),n,m))
    print('overlaps mm3:',hits); print('board to box parts under 10 mm:',sorted(near)[:25])
    a=cq.Assembly(name='heater-controller-enclosure')
    for n,s,c,g in S: a.add(s,name=n.replace(' ','_').replace(',','').replace('/','_'),color=cq.Color(*c))
    a.add(pcb,name='pcb',color=cq.Color(.02,.25,.1)); a.add(cq.Compound.makeCompound([s for _,_,s,_ in BP]),name='board_parts',color=cq.Color(.3,.3,.32))
    a.export(sys.argv[1]); print('ok')
