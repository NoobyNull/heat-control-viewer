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
OUT=(76,57); LAMP=[(OUT[0]-19.4,106),(OUT[0]+19.4,106)]; UNIT=(252,109); OLED=(180,88); KN=(180,36); ST=(252,62)
SX=98.5; SZ=(16,104); BK=(SX-37.5,SX+37.5,36,61); YB=262.2; YD=260.2; ZD=(12,108); TC=[(y,z) for z in(55,82) for y in(110,140,170,200)]
cuts=[box(OUT[0]-36,OUT[0]+36,-1,t+1,OUT[1]-17,OUT[1]+17), box(OLED[0]-28.5,OLED[0]+28.5,-1,t+1,OLED[1]-15,OLED[1]+15), cyl('y',(KN[0],-1,KN[1]),9,t+2), cyl('y',(ST[0],-1,ST[1]),22.3,t+2)]
cuts+=[cyl('y',(x,-1,z),8,t+2) for x,z in LAMP+[UNIT]]+[box(W-t-1,W+1,y-8.4,y+8.4,z-4.1,z+4.1) for y,z in TC]
cuts+=[cyl('x',(-1,236,42),22,t+2), cyl('x',(W-t-1,50,60),12.5,t+2)]+[cyl('x',(x,234,104),15.5,t+2) for x in(-1,W-t-1)]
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
for n,(x,z) in (('outlet light zone 1',LAMP[0]),('outlet light zone 2',LAMP[1]),('unit status light',UNIT)): add(n,cyl('y',(x,-4,z),10,4).edges('<Y').fillet(1.5).union(cyl('y',(x,0,z),7.8,20)),(.82,.84,.86))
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
add('mains cord grip',gland('L',236,42,21),BLK); add('link gland in',gland('L',234,104,15),BLK); add('link gland out',gland('R',234,104,15),BLK); add('cutoff gland',gland('R',50,60,12),BLK)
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
# low-voltage wires. Pin positions are the board's own pads. DZ: height of a terminal's wire entry
DZ=ZB+4; LV=[]
def run(n,pts,c,d=1.4):
    pts=[cq.Vector(*q) for q in pts]; v=pts[1]-pts[0]; p=cq.Workplane('XY').spline(pts); LV.append((n,p.val(),d))
    add(n,cq.Workplane(cq.Plane(origin=pts[0],normal=v)).circle(d/2).sweep(p,isFrenet=True),c,'lv')
def plug(n,xs,y,z0,z1): add(n,box(min(xs)-1.3,max(xs)+1.3,y-1.3,y+1.3,z0,z1),(.07,.07,.08),'lv')
RD,BL,WT,GN,YL,OR,VI,BR,BK2=(.8,.1,.08),(.12,.3,.75),(.93,.93,.9),(.1,.6,.25),(.92,.78,.1),(.95,.5,.1),(.5,.25,.7),(.42,.26,.14),(.08,.08,.09)
# STOP: first closed contact to J2, second to J33
for i,(x,z) in enumerate(((242,76),(242,48),(262,76),(262,48))): add(f'STOP terminal {i+1}',cyl('y',(x,52,z),5,2.5),BRS,'lv')
run('STOP contact 1 to J2 V5',[(182.9,110.5,DZ),(183,98,DZ),(196,78,40),(225,68,46),(240,62,48),(242,54,48)],RD)
run('STOP contact 1 to J2 OUT',[(188,110.5,DZ),(188,99,DZ),(200,82,40),(226,72,50),(239,66,72),(242,54,76)],RD)
run('STOP contact 2 to J33 IN',[(172.7,152.5,DZ-1),(172.7,156,DZ+5),(173.5,152,58),(176,128,66),(190,98,68),(225,76,66),(256,66,56),(262,54,48)],BL)
run('STOP contact 2 to J33 OUT',[(169.2,152.5,DZ-1),(169.2,157,DZ+5),(171,154,61),(173.5,128,69),(188,95,71),(225,73,70),(256,64,76),(262,54,76)],BL)
# over-temperature cutoff loop on J3: heatsink switch, then out through the cutoff gland
run('CUTOFF J3 to outside sensor',[(194.4,110.5,DZ),(194.6,102,DZ),(212,92,38),(255,78,50),(282,56,59),(293,50,58.6),(301,50,58.4),(W+20,50,58.4)],OR)
run('CUTOFF J3 to heatsink switch',[(199.5,110.5,DZ),(199.5,105,DZ+2),(198,102,56),(188,112,86),(160,170,96),(112,238,96),(101.5,254,88)],OR)
run('CUTOFF heatsink switch to outside sensor',[(95.5,254,88),(106,238,100),(158,166,100),(190,105,96),(235,84,90),(274,66,74),(293,50,61.7),(301,50,61.6),(W+20,50,61.6)],OR)
# display and knob, plug-on leads
XD=[172.4+2.54*i for i in range(7)]; XE=[229.5+2.54*i for i in range(7)]
add('display plug',box(XD[0]-1.3,XD[-1]+1.3,10.7,22,102.5,105.1),(.07,.07,.08),'lv'); plug('display plug J8',XE,114,ZB+3,ZB+17)
for i,(n,c) in enumerate(zip(('RST','DC','CS','CLK','DIN','GND','3V3'),(WT,GN,YL,OR,BL,BK2,RD))):
    a,b=XD[i],XE[i]; run('display '+n,[(a,21.5,103.8),(a,30,103),(a+12,52,97),(b-12,92,86),(b,111,66),(b,114,ZB+16.5)],c,1.3)
XK=[215.6+2.54*i for i in range(5)]; plug('knob plug J9',XK,114,ZB+3,ZB+17)
for i,(n,c) in enumerate(zip(('A','B','SWITCH','3V3','GND'),(YL,GN,WT,RD,BK2))):
    a,b=175+2.5*i,XK[i]; run('knob '+n,[(a,11.4,36),(a,20,36),(a+8,48,46),(b-10,88,57),(b,111,58),(b,114,ZB+16.5)],c,1.3)
# lights: one 3-wire chain, J10 to unit status, then outlet 2, then outlet 1
XL=[204.4,206.9,209.5]; plug('lights plug J10',[204.4,212],114,ZB+3,ZB+17)
for i,(n,c) in enumerate(zip(('5V','DATA','GND'),(RD,GN,BK2))):
    o=(i-1)*2; run('lights '+n+', J10 to unit status',[(XL[i],114,ZB+16.5),(XL[i],112,60),(XL[i]+4,96,100+o),(236+o,56,113),(UNIT[0]+o,30,UNIT[1]),(UNIT[0]+o,19.8,UNIT[1])],c,1.3)
    U=UNIT; A,B=LAMP[1],LAMP[0]      # flat 3-wire ribbon: the order mirrors at each light
    run('lights '+n+', unit status to outlet 2',[(U[0]+o,19.8,U[1]+2.4),(U[0]+o*.6-1,27,U[1]+4+o*.7),(236,27,117+o),(180,26,118+o),(112,27,115+o),(A[0]-o*.6+7,28,A[1]+1+o*.6),(A[0]-o,19.8,A[1])],c,1.3)
    run('lights '+n+', outlet 2 to outlet 1',[(A[0]-o,19.8,A[1]+2.4),(A[0]-o*.6-5,27,A[1]+6-o*.7),(76,28,113-o),(B[0]+o*.6+2,28,B[1]+3-o*.7),(B[0]+o,19.8,B[1])],c,1.3)
# link cables: IN on the left wall, OUT on the right, same height, so chained boxes connect straight across.
# Each carries the CAN pair with its ground (J30 in, J31 out) and three stop-loop cores (J36).
# The IN cable keeps its outer jacket on until it is past the 120V side.
ring=lambda k,r=2.5:(r*math.cos(k*math.pi/3),r*math.sin(k*math.pi/3))
def ends(k): a,b=ring(k); return [(284,234+a*1.3,104+b*1.3),(294,234+a,104+b),(303,234+a,104+b),(313,234+a,104+b),(W+22,234+a,104+b)]
run('link cable from previous box',[(-66,234,104),(-20,234,104),(10,234,104),(40,231,107),(100,222,115),(160,216,114),(184,200,104),(186,190,98)],(.1,.25,.5),7)
run('link cable to next box',[(W+19,234,104),(W+40,234,104),(W+66,234,104)],(.1,.25,.5),7)
JE=lambda k:(186+ring(k,2)[0],191,98+ring(k,2)[1])
for i,(n,c) in enumerate((('G',BK2),('L',BL),('H',WT))):
    x=(222.1,218.6,215.1)[i]; k=(0,1,2)[i]; run('CAN in '+n+' to J30',[JE(k),(189+i*-1.2,182,93+i*2),(203-i*1.2,184+i*1.2,89+i*1.6),(218-i*1.8,206,79),(222.5-i*2.6,234,62),(x+.5,243.5,42),(x,239,DZ-1),(x,233.5,DZ-1)],c,1.3)
    x=(210.5,207,203.5)[i]; run('CAN out '+n+' to J31',[(x,233.5,DZ-1),(x,240,DZ-1),(x+6,246.5+i*2.4,35),(224,249+i*2.4,37),(246,247.5+i*2.4,62),(268,241+i*2.2,92)]+ends(3+i),c,1.3)
for k,(n,c) in enumerate((('RTN',BR),('IN',VI),('FEED',YL),('RTN',BR),('OUT',VI),('FEED',YL))):
    x=195-3.5*k; o=k%3; z=66+o*1.9
    if k<3: run(f'stop loop in {n} to J36',[JE((5,4,3)[o]),(189-o*2.4,178,82),(x,161,60),(x,157,DZ+8),(x,152.5,DZ-1)],c,1.3)
    else: run(f'stop loop out {n} to J36',[(x,152.5,DZ-1),(x,156,DZ+4),(x+1,154.5,z-6),(x+8,153,z),(222+o*1.5,164-o*1.8,z+1),(236+o*1.8,204,z+6),(258,231-o*1.8,z+28)]+ends(o),c,1.3)
add('cutoff cable',cyl('x',(W+19,50,60),5.2,40),(.15,.15,.16),'lv')
# board earth lug to the ground bar, under and in front of the 120V wires
add('board earth J17 to ground bar',cq.Workplane(cq.Plane(origin=(174,118.4,ZB+6),normal=(0,-.5,.6))).circle(2).sweep(cq.Workplane('XY').spline([cq.Vector(*q) for q in[(174,118.4,ZB+6),(172,108,41),(160,98,30),(110,96,21),(40,98,21),(17,110,24),(12,121,31)]]),isFrenet=True),GRD,'lv')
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
