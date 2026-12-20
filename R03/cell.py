import os, cadquery as cq, numpy as np, csv,sys, itertools,math
from pathlib import Path
D=Path(__file__).resolve().parent;os.chdir(D);S=D
items=list(csv.reader(open("items.csv")))
axes=np.load('axes.npy')
def move(s,a):return s.moved(cq.Plane(tuple(a[:3,3]),tuple(a[:3,0]),tuple(a[:3,2])).location)
def load(n):return cq.Shape.importBrep(n+'.brep')
parts=[]
for k,(i,n,col,role,*data) in enumerate(items):
 i=int(i);a=np.eye(4);a[:3]=np.array(data[:12],float).reshape(3,4)
 if role=='actuator':s=load('M'+str(i+1))
 else:s=move(load(n),a)
 parts.append((i,n+'_'+str(k),role,s))
def tf(p,z,q):
 x,y,w=z;h=np.array([[0,-w,y],[w,0,-x],[-y,x,0]])
 r=np.eye(3)+math.sin(q)*h+(1-math.cos(q))*(h@h)
 a=np.eye(4);a[:3,:3]=r;a[:3,3]=p-r@p;return a
def fk(q):
 tr=[np.eye(4)]
 for a,v in zip(axes,q):tr.append(tr[-1]@tf(a[:3,3],a[:3,2],math.radians(v)))
 return tr
home=[0,72,88,0,-31,0]
keys=np.array([home,[28,51,76,24,-37,45],[-22,74,107,-32,-39,-60],[-12,87,80,18,7,35],home],float)
def trajectory(t):
 k=min(3,int(t/4));x=t/4-k
 return keys[k]+(keys[k+1]-keys[k])*(x**3*(10-15*x+6*x*x))
nodes=[(0,0,-164,-46),(0,0,-164,-90),(0,0,-95,-90),(1,0,-65,-65),(1,0,0,-57),(2,0,57,-58),(2,0,58,44),(2,43,15,45),(2,117,15,45),(2,160,0,49),(3,160,46,50),(3,192,41,15),(3,244,39,15),(3,266,41,12),(4,294,44,6),(4,320,46,-7),(4,320,39,-45),(5,320,0,-51),(5,343,0,-48),(5,374,18,-36),(5,385,22,-29)]
def route(ts,steps=3):
 p=np.array([(ts[j]@[x,y,z,1])[:3] for j,x,y,z in nodes])
 for _ in range(steps):
  p=np.vstack([p[0],np.stack([p[:-1]*.75+p[1:]*.25,p[:-1]*.25+p[1:]*.75],axis=1).reshape(-1,3),p[-1]])
 return p

import json
import trimesh as tm
from collections import defaultdict
from math import pi,cos,sin,radians
X,Y,Z=np.eye(3)
def T(p):
 a=np.eye(4);a[:3,3]=p;return a
def B(x,u,y,v,z,w,r=0):
 s=cq.Solid.makeBox(u-x,v-y,w-z,(x,y,z))
 return s.fillet(r,s.Edges()) if r else s
def C(r,h,p,z=Z):return cq.Solid.makeCylinder(r,h,tuple(p),tuple(z))
def ring(r,b,h,p,z=Z):return C(r,h,p,z).cut(C(b,h+2,np.array(p)-z,z))
def tube3(p,r):
 e=cq.Edge.makeSpline([cq.Vector(*a) for a in p],tol=1e-5)
 return cq.Solid.sweep(cq.Wire.makeCircle(r,tuple(p[0]),e.tangentAt(0)),[],e,True,True)
# Replace the four through holes with tap-drill geometry for the R03 backplate.
tool=load('S2_06_Tool38')
for k in range(4):
 a=pi/4+k*pi/2;point=np.array([411.2,19*cos(a),19*sin(a)])
 tool=tool.fuse(C(1.85,6,point,X)).cut(C(1.25,8,point-X,X)).clean()
assert tool.isValid()
parts[-1]=(6,'S2_06_Tool38_R3_68','frame',tool)
def polygon(p,r,axis,n=6):
 return cq.Workplane(cq.Plane(origin=tuple(p),normal=tuple(axis))).polygon(n,2*r).extrude(2).val()
def mesh(s):
 v,f=s.tessellate(.065,.18);return tm.Trimesh(vertices=[x.toTuple() for x in v],faces=f,process=False)
teal='207C8C';gold='F39831';ice='E1E8ED';ink='243848';steel='92AAB9';rubber='344653'
extra=[];weights={}
# link 7/8 slides, 9 workcell, 10 payload
def add(i,n,s,col=teal,process='model',density=1.24):
 if i in (6,7,8):s=s.translate((417.2,0,0))
 assert s.isValid() and len(s.Solids())==1,(n,len(s.Solids()))
 extra.append((i,n,col,s,process))
 weights[n]=round(s.Volume()*.001*density,3)
def build():
 # M3 clearance on the 38 mm pitch circle
 plate=B(0,8,-20,20,-40,40,1.5)
 for k in range(4):
  a=pi/4+k*pi/2;p=np.array([0,19*cos(a),19*sin(a)])
  plate=plate.cut(C(1.8,10,p-X,X))
  add(6,'Bolt_M3_'+str(k+1),C(1.20,5,p-X*5,X).fuse(C(1.46,8,p,X)).fuse(C(2.75,3,p+8*X,X)).cut(polygon(p+9.5*X,1.45,X)),steel,'fastener',7.85)
 for angle in [-45,75,195]:
  a=radians(angle)
  plate=plate.cut(C(2.7,4,(-1,13.5*cos(a),13.5*sin(a)),X))
 for z in [-36,36]:
  for y in [-11,11]:plate=plate.cut(C(1.8,10,(-1,y,z),X))
 add(6,'G01_Backplate',plate,teal,'print')
 for k,side in enumerate((-1,1)):
  tag=['A','B'][k];g=7+k
  # End brackets, two shafts, opposite-hand screw envelope
  block=B(8,48,-18,18,32,40,1)
  for y in [-11,11]:
   block=block.cut(C(1.35,13,(7,y,36),X))
   add(6,'Bolt_End_'+tag+str(y),C(1.3,16,(0,y,36*side),X).fuse(C(2.7,3,(-3,y,36*side),X)),steel,'fastener',7.85)
  for y in [-10,0,10]:block=block.cut(C(3.3 if not y else 2.65,12,(38,y,30),Z))
  if side<0:block=block.mirror('XY')
  add(6,'G02_End_'+tag,block,teal,'print')
  jaw=B(30,49,-15,15,2,11,1.4).fuse(B(47,92,-10,10,2,9,1.4)).clean()
  for y in [-10,0,10]:jaw=jaw.cut(C(3.35 if not y else 2.7,13,(38,y,0)))
  jaw=jaw.cut(B(54,68,-5,5,0,12,1.8))
  pad=B(70,92,-9,9,0,2,.65)
  add(g,'G03_Jaw_'+tag,jaw if side>0 else jaw.mirror('XY'),ice,'print')
  add(g,'G04_Pad_'+tag,pad if side>0 else pad.mirror('XY'),gold,'flex',1.17)
  add(6,'Rod_'+tag,C(2.5,80,(38,10*side,-40)),steel,'shaft',7.85)
  # Guard attached to both end brackets
  add(6,'G05_Shield_'+tag,B(12,47,18,20, -39,39,.75).translate((0,0,0) if side>0 else (0,-38,0)),ink,'print')
 add(6,'Screw_RL',C(3,80,(38,0,-40)),steel,'shaft',7.85)
 add(6,'Drive',B(24,48,-13,13,-65,-40,2),ink,'envelope',3.2)
 add(6,'Socket',B(17,24,-5,5,-62,-54,.9),gold,'envelope')
 # Snap saddles on the edges of the long through-slot
 for x in (68,87):
  clip=B(x,x+10,8,23,33.25,36).fuse(B(x,x+10,21.25,23,23,35),B(x,x+10,17,23,23,24.75),B(x,x+10,8,9.75,24,35),B(x,x+10,8,13,23,24.75),B(x,x+10,12,18,35,39),ring(8.3,6.1,10,(x,15,45),X)).clean()
  clip=clip.cut(C(6.1,12,(x-1,15,45),X)).cut(B(x-1,x+11,10.6,19.4,48,55))
  add(2,'P01_Snap_'+str(x),clip,teal,'flex')
 # Cable guide on wrist motor, relieved split band
 strap=ring(28.8,26.85,8,(248,0,0),X).cut(B(247,257,-32,-24,-9,9))
 strap=strap.fuse(B(248,256,25.8,35,8,14),ring(8.7,6.65,8,(248,40,14),X)).clean()
 strap=strap.cut(C(6.65,10,(247,40,14),X)).cut(B(247,257,44,51,10,18))
 add(3,'P02_Band',strap,teal,'flex')
 # J1 mechanical stop study, yaw lug and fixed stops
 add(1,'S01_Lug',B(-7,7,-85.5,-78,51,63,1).cut(C(53,12,(0,-89,0),Y)),gold,'print')
 for j,a in enumerate([-55,55]):
  stop=B(-6,6,-111,-79,55,64,1).fuse(B(-6,6,-110,-97,54,58)).cut(C(55,40,(0,-112,0),Y)).clean()
  add(0,'S02_Stop_'+str(j),stop.rotate((0,0,0),(0,1,0),a),teal,'print')
 # Camera on an independent gantry
 foot=B(156,254,-175,-167,-300,-220,2)
 for x in [166,244]:
  for z in [-288,-232]:foot=foot.cut(C(3.4,10,(x,-176,z),Y))
 add(9,'C01_Foot',foot,teal,'print')
 add(9,'C02_Post',B(190,220,-167,458,-275,-245).cut(B(193,217,-168,459,-272,-248)),steel,'extrusion')
 add(9,'C03_Boom',B(190,220,458,478,-275,24).cut(B(193,217,461,475,-276,25)),steel,'extrusion')
 for k,z in enumerate([-245,-36]):
  add(9,'C04_Cleat_'+str(k),B(190,220,431,458,z,z+16,1).cut(B(189,221,430,452,z+6,z+17)),teal,'print')
 shoe=B(163,247,452,458,-18,18,1)
 for x in [172,238]:
  for z in [-10,10]:shoe=shoe.cut(C(1.8,8,(x,451,z),Y))
 add(9,'C05_CameraTray',shoe,teal,'print')
 add(9,'RGBD',B(160,250,428,452,-15,15,3),ink,'envelope')
 for k,x in enumerate([174,205,236]):
  add(9,'Lens_'+str(k),C(7,5,(x,428,0),-Y),'159FBB' if k==1 else '586D7B','envelope')
 add(9,'C06_WireDuct',B(220,231,-111,412,-267,-253).cut(B(222,232,-112,413,-265,-255)),ink,'extrusion')
 add(9,'C07_TopDuct',B(220,231,461,475,-215,-70).cut(B(222,232,463,473,-216,-69)),ink,'extrusion')
 # Controller enclosure and two separated power domains
 box=B(-322,-164,-175,58,-175,77,5).cut(B(-318,-168,-171,54,-171,80))
 for k in range(9):
  for y in [-146,20]:box=box.cut(B(-325,-315,y,y+16,-151+k*22,-144+k*22,1))
 box=box.cut(C(9,10,(-171,-129,-90),X)).cut(C(8,10,(-240,-128,-177),Z)).cut(C(8,10,(-280,-128,-177),Z))
 add(9,'E01_Cabinet',box,ice,'envelope')
 add(9,'E02_Backpanel',B(-317,-169,-170,52,-171,-166),steel)
 for k,(x,c) in enumerate([(-308,teal),(-238,ink)]):
  add(9,'PSU_'+['48V','24V'][k],B(x,x+60,-160,-54,-166,-52,3),c,'envelope')
 add(9,'Bus_Controller',B(-308,-218,-35,35,-166,-113,2),teal,'envelope')
 add(9,'Brake_Dump',B(-211,-179,-35,35,-166,-113,2),gold,'envelope')
 add(9,'E03_Partition',B(-315,-172,-48,-44,-166,39),steel)
 add(9,'E04_Door',B(-322,-164,-175,58,77,81,1.5),ink)
 add(9,'Estop_Collar',C(25,8,(-206,15,81)),'EDB326')
 add(9,'Estop',C(16,16,(-206,15,89)),'DF423C')
 add(9,'E05_Gland',ring(11,6,7,(-164,-129,-90),X),rubber,'flex')
 add(9,'E06_Gland',ring(10,5,6,(-240,-128,-175),-Z),rubber,'flex')
 # Side inspection camera on a short pedestal
 pedestal=B(476,546,-175,-167,-38,38,1.5).fuse(B(524,534,-168,-109,-24,24,1)).clean()
 for zz in [-27,27]:pedestal=pedestal.cut(C(2.7,12,(487,-177,zz),Y))
 add(9,'C08_SideStand',pedestal,teal,'print')
 add(9,'SideCam',B(504,524,-140,-110,-23,23,2),ink,'envelope')
 add(9,'SideLens',C(9,6,(504,-125,0),-X),'159FBB','envelope')
 add(9,'E07_Gland',ring(10,5,6,(-280,-128,-175),-Z),rubber,'flex')
 add(10,'Block',B(-15,15,-20,20,-12,12,1.2),'DB4939','sample',.65)
import motion as m
def pose(t):
 q,g=m.state(t);A=fk(q)
 obj=T(m.start)@tf(np.zeros(3),Y,radians(-24))
 if t>=11:obj=T(m.end)@tf(np.zeros(3),Y,radians(24))
 elif t>=5:obj=A[6]@np.linalg.inv(fk(m.pick)[6])@obj
 return A+[A[6]@T(-Z*g/2),A[6]@T(Z*g/2),np.eye(4),obj]
def cables(ts):
 path=route(ts)
 def mp(i,*p):return (ts[i]@[*p,1])[:3]
 def near(i,*p):
  a=mp(i,*p)
  return path[np.linalg.norm(path-a,axis=1).argmin()]
 branches=[
 [path[0],[0,-169,-19],[11,-170,5],[18,-166,10]],
 [near(1,0,-11,-59),mp(1,10,-12,-58),mp(1,18,-10,-52),mp(1,18,-10,-45.5)],
 [near(2,160,0,49),mp(2,159,-27,49),mp(2,160,-36,36),mp(2,160,-36,19),mp(2,160,-30,15.5)],
 [near(3,244,39,15),mp(3,245,40,-16),mp(3,246,19,-37),mp(3,246,5,-36),mp(3,246,0,-29.5)],
 [near(4,320,20,-45),mp(4,320,1,-58),mp(4,320,-30,-49),mp(4,320,-40,-24),mp(4,320,-30,-14)],
 [path[-1],mp(5,382,14,-36),mp(5,376,4,-36),mp(5,375,0,-29.5)],
 [path[-1],mp(5,400,24,-47),mp(6,413,13,-59),mp(6,425,0,-58),mp(6,431,0,-58),mp(6,434.0,0,-58)],
 [[-157,-129,-90],[-103,-129,-90],[-44,-129,-90],near(0,0,-129,-90)],
 [[-240,-128,-181],[-232,-145,-236],[-145,-154,-260],[70,-150,-310],[155,-149,-318],[203,-149,-318],[226,-149,-296],[226,-149,-266],[226,-125,-260],[226,380,-260],[226,436,-260],[226,453,-260],[226,468,-245],[226,468,-225],[226,468,-60],[226,468,-37],[226,456,-30],[226,439,-30],[226,436,-22],[226,436,-15.2]],
 [[-280,-128,-181],[-280,-130,-277],[-249,-155,-348],[418,-159,-348],[514,-159,-316],[514,-151,-97],[514,-129,-58],[514,-125,-38],[514,-125,-23.2]]]
 return [path]+[np.asarray(b,float) for b in branches]
def smooth(p,steps=2):
 for k in range(steps):
  p=np.vstack([p[0],np.stack([p[:-1]*.75+p[1:]*.25,p[:-1]*.25+p[1:]*.75],axis=1).reshape(-1,3),p[-1]])
 return p
def paths(ts):
 return [p if i==0 else smooth(p) for i,p in enumerate(cables(ts))]
radii=[4.7]+[1.95]*6+[2.25,4.7,3,2.7]
names=['Main']+['J'+str(j) for j in range(1,7)]+['Tool','Power','RGBD','Side']
def objects():
 return [(i,('Envelope_J'+str(i+1) if r=='actuator' else n),items[k][2],s,r) for k,(i,n,r,s) in enumerate(parts)]+extra
def surf(v):
 return np.linalg.norm(np.diff(v,axis=0),axis=1).sum()
def savecache():
 build()
 for i,n,c,s,t in extra:s.exportBrep('tmp_'+n+'.brep')
 json.dump([(i,n,c,t,weights[n]) for i,n,c,s,t in extra],open('temp.json','w'))
def cache():
 if not Path('temp.json').exists():savecache();return
 for i,n,c,t,w in json.load(open('temp.json')):
  extra.append((i,n,c,load('tmp_'+n),t));weights[n]=w
if __name__=='__main__':savecache()




