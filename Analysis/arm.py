"""Six-axis arm. CAD lengths are mm, angles are degrees, density is g/cm³."""
import cadquery as cq, numpy as np, math, csv, sys
from pathlib import Path
from math import sin,cos,radians,pi
P=Path.cwd();N=P/'pieces';N.mkdir(exist_ok=True)
X=np.array([1.,0,0]);Y=np.array([0.,1,0]);Z=np.array([0.,0,1]);O=0*X
def T(p=O,z=Z,x=X):
 a=np.eye(4);a[:3,3]=p;a[:3,:3]=np.stack((x,np.cross(z,x),z),axis=1);return a
def R(t):return np.array([cos(radians(t)),sin(radians(t)),0])
def move(s,a):return s.moved(cq.Plane(tuple(a[:3,3]),tuple(a[:3,0]),tuple(a[:3,2])).location)
def B(x,X,y,Y,z,Z):return cq.Solid.makeBox(X-x,Y-y,Z-z,(x,y,z))
def C(r,h,p=O,z=Z):return cq.Solid.makeCylinder(r,h,tuple(p),tuple(z))
def ring(r,b,h,p,z):return C(r,h,p,z).cut(C(b,h+2,p-z,z))
def fan(n,r,t,p,z=Z,x=X):
 return [p+r*(x*cos(radians(t+i*360/n))+np.cross(z,x)*sin(radians(t+i*360/n))) for i in range(n)]
def cut(s,tools):
 for i in tools:s=s.cut(i)
 return s
def fuse(a,*b):
 for i in b:a=a.fuse(i)
 return a.clean()
def oblong(p,q,w,h,z):
 x=(q-p)/np.linalg.norm(q-p)
 return fuse(C(w,h,p,z),C(w,h,q,z),move(B(0,np.linalg.norm(q-p),-w,w,0,h),T(p,z,x)))
def simpl(s):
 if len(s.Solids())==1:return s.Solids()[0]
 return s
parts={};instances=[];joints=[];inventory=[];bolts=[];proxies=[]
def put(i,n,shape=None,col='DEDFDE',a=None,role='frame',rho=2.7,mass=0):
 if a is None:a=T()
 if shape is not None and n not in parts:
  shape=simpl(shape)
  assert shape.isValid() and len(shape.Solids())>=1,(n,len(shape.Solids()))
  parts[n]=shape
  if __name__=='__main__' and n.startswith(('P0','A0','S2_0')):shape.exportStep(str(N/(n+'.step')))
 if shape is not None:mass=shape.Volume()*rho/1000
 v=(a@np.r_[shape.Center().toTuple(),1])[:3] if shape is not None else a[:3,3]
 instances.append((i,n,col,a,role,mass,v))
 return shape
def frame(i,n,s,col):
 print(n,len(s.Solids()),'V',round(s.Volume()),flush=True)
 assert len(s.Solids())==1
 put(i,'S2_'+n,s,col)
def bolt(i,d,L,seat,z,grip):
 name='S2_M%gX%g_G%g'%(d,L,grip)
 name=name.replace('.','p')
 if name not in parts:
  r={6:5,4:3.5,3:2.75,2.5:2.25}[d];hexsize={6:5,4:3,3:2.5,2.5:2}[d]
  hexagon=cq.Workplane('XY',origin=(0,0,d*.42)).polygon(6,hexsize*2/3**.5).extrude(d).val()
  core={6:2.42,4:1.6,3:1.2,2.5:.98}[d]
  s=fuse(C(r,d),C(d/2,grip,-Z*grip),C(core,L-grip,-Z*L)).cut(hexagon)
 else:s=parts[name]
 put(i,name,s,'374451',T(seat,z,X if abs(z[0])<.1 else Y),'screw',7.85)
def holes(s,i,points,z,d,L,g,h,cb=0):
 for p in points:
  s=s.cut(C(d/2+.23,h+2,p-z,z))
  if cb:s=s.cut(C(cb,h-g+1,p+g*z,z))
  bolt(i,d,L,p+g*z,z,g)
 return s
# Each motor is placed at its output plane, +Z along the output axis.
P1=-95*Y;P2=25*Z;P3=160*X-29.5*Z;P4=282*X;P5=320*X+22.2*Z;P6=411.2*X
A=[None,T(P1,Y,X),T(P2),T(P3,-Z,X),T(P4,X,Y),T(P5),T(P6,X,Y)]
def motor(j,kind):
 t=A[j];p,z,x=t[:3,3],t[:3,2],t[:3,0]
 if kind=='60-39':
  m=t@T(-38*Z);wt=750
  env=[(-67,-48.5,28.5),(-48.5,-6,39.5),(-6,-.5,28),(-.5,0,20)]
 elif kind=='45-36':
  m=t@T(-35*Z)@T(O,-Y,X);wt=349
  env=[(-54.5,-1,27.5),(-1,0,18.5)]
 else:
  m=t@T(O,Z,R(45))@T(-12.5*Z)@T(O,Y,X);wt=262
  env=[(-45.2,-1,26.5),(-1,0,18.5)]
 put(j-1,'CM2_AK'+kind,None,'263949',m,'actuator',mass=wt)
 instances[-1]=(*instances[-1][:-1],p+z*((env[0][0])/2))
 proxies.append((j-1,'M'+str(j),fuse(*[C(r,b-a,p+z*a,z) for a,b,r in env])))
for k,v in enumerate(['60-39','60-39','45-36','45-10','45-10','45-10']):motor(k+1,v)
def rear60(s,i,p,z):
 return holes(s,i,fan(8,34,34.88,p-48.5*z,z),-z,3,10,8,8)
def out60(s,i,p,z,h):
 return holes(s,i,fan(3,15,57.9,p,z),z,4,8,5,h,3.85)
def rear45(s,i,p,z,x):
 return holes(s,i,fan(4,23.5,45,p-45.2*z,z,x),-z,2.5,10,6,6)
def out45(s,i,p,z,x):
 # After normalization about X the AK45-10 hole at +90 degrees is at -90 degrees
 return holes(s,i,fan(3,13.5,-45,p,z,x),z,2.5,10,6,6)
# Ground housing, rear motor shoulder, bearing outer seat and cable exit
b=fuse(ring(72,30,8,P1-56.5*Y,Y),ring(55,41,47.5,P1-48.5*Y,Y),ring(55,50,10,P1-Y,Y))
b=b.cut(C(46.4,2.5,P1-3*Y,Y))
b=rear60(b,0,P1,Y)
b=cut(b,[C(3.3,12,p,Y) for p in fan(6,63,0,P1-58*Y,Y)])
b=b.cut(B(-10,10,-141,-110,-60,-39))
# Peripheral mounting feet below the protruding controller
b=fuse(b,ring(72,54,23.5,P1-80*Y,Y))
b=cut(b,[C(3.3,35,p,Y) for p in fan(6,63,0,P1-81*Y,Y)])
b=b.cut(B(-12,12,-175,-151,-74,-52))
frame(0,'00_BearingBase',b,'293E50')
put(0,'S2_61816_Outer',ring(50,46.8,10,P1-Y,Y),'8B99A6',role='bearing',rho=7.85)
put(1,'S2_61816_Inner',ring(43.2,40,10,P1-Y,Y),'8797A6',role='bearing',rho=7.85)
put(0,'S2_61816_Seal',ring(46.7,43.3,9,P1-.5*Y,Y),'25272A',role='bearing',rho=2)
# Yaw rotor and shoulder bracket
l=fuse(C(40,9,P1,Y),C(42.5,1,P1+9*Y,Y),C(53,7,P1+10*Y,Y),B(-24,24,-78,0,-31.5,-23.5),C(41,8,-31.5*Z))
l=l.cut(C(30,12,-33*Z))
l=rear60(out60(l,1,P1,Y,17),1,P2,Z)
l=l.cut(C(6,20,P1-Y,Y))
frame(1,'01_Turntable',l,'35738A')
# Shoulder arm rises to elbow carrier
l=fuse(oblong(P2,P2+160*X,21,8,Z),C(25,8,P2),C(30,8,P2+160*X))
l=out60(l,2,P2,Z,8)
l=holes(l,2,fan(4,23.5,45,160*X+25*Z),Z,3,12,8,8)
l=l.cut(C(6,10,P2-Z)).cut(C(8,10,160*X+24*Z))
l=l.cut(oblong(39*X+24*Z,116*X+24*Z,10,10,Z))
frame(2,'02_Upper160',l,'E0E8EC')
# Elbow output includes three locating pins
l=fuse(C(23,7,P3,-Z),B(160,236.8,-20,20,-36.5,-29.5),B(230.8,236.8,-20,20,-29.5,0),C(29,6,230.8*X,X))
l=holes(l,3,fan(6,13.5,30,P3,-Z),-Z,3,10,7,7)
l=cut(l,[C(2.12,3.1,p+Z,-Z) for p in fan(3,12,60,P3,-Z)])
l=l.cut(C(5,10,P3+Z,-Z)).cut(C(7,9,229*X,X))
l=rear45(l,3,P4,X,Y)
frame(3,'03_Forearm',l,'35738A')
# Wrist orthogonal carriers
l=fuse(C(19,6,P4,X),B(282,288,-15,15,-29,0),B(288,320,-15,15,-29,-23),C(29,6,320*X-29*Z))
l=rear45(out45(l,4,P4,X,Y),4,P5,Z,X)
l=l.cut(C(5,8,P4-X,X)).cut(C(6,8,320*X-30*Z,Z))
frame(4,'04_RollFork',l,'E0E8EC')
l=fuse(C(19,6,P5),B(320,366,-15,15,22.2,28.2),B(360,366,-15,15,0,22.2),C(29,6,360*X,X))
l=rear45(out45(l,5,P5,Z,X),5,P6,X,Y)
l=l.cut(C(5,8,P5-Z)).cut(C(6,8,359*X,X))
frame(5,'05_PitchFork',l,'35738A')
# J6 flush adapter. Recess heads so the next plate can seat.
U=420.2*X
s=holes(ring(34,5,9,P6,X),6,fan(3,13.5,-45,P6,X,Y),X,2.5,10,6,9,2.7)
outer=[U+i*22*Y+j*18*Z for i in [-1,1] for j in [-1,1]]
s=cut(s,[C(1.25,11,p+X,-X) for p in outer])
frame(6,'06_DrivePlate',s,'E78C32')
# flat table plate, M6 tapped through, M8 through holes for table
b=B(-100,100,-187,-175,-90,90)
b=cut(b,[C(4.5,15,i*85*X-188*Y+j*75*Z,Y) for i in [-1,1] for j in [-1,1]])
for p in fan(6,63,0,-175*Y,Y):
 b=b.cut(C(2.5,14,p+Y,-Y))
 bolt(0,6,40,p+31.5*Y,Y,31.5)
put(0,'A01_Bench',b,'84959F')
# cradle, CNC aluminum. Tilted camera face with twin mounting holes
cc=U+4*X+74*Y
cam=T(cc,Z,R(-30))
def camShape(a):return move(a,cam)
def pt(x,y,z):return (cam@np.array([x,y,z,1.]))[:3]
s=B(420.2,427.2,-28,28,-27,27)
s=holes(s,6,outer,X,3,12,7,7)
back=[U+i*10*Y+j*10*Z for i in [-1,1] for j in [-1,1]]
for p in back:
 s=s.cut(C(1.7,9,p-X,X)).cut(C(3,4.2,p-X,X))
 bolt(6,3,8,p+3.2*X,-X,3.8)
# polygonal neck contacts the lower edge of the inclined camera support
def prism(coords,h):
 return cq.Workplane('XY',origin=(0,0,-h/2)).polyline(coords).close().extrude(h).val()
neck=prism([(420.2,26),(427.2,26),(427.2,38),tuple(pt(-.4,-29,0)[:2]),tuple(pt(-.4,-15,0)[:2]),tuple(pt(-4.8,-15,0)[:2]),tuple(pt(-4.8,-31,0)[:2]),(420.2,36)],22)
s=fuse(s,neck,camShape(B(-5,0,-17,15,-18,18)))
# Cable tie slots on the side tab of the aluminum mount
s=fuse(s,B(420.2,427.2,29,41,-47,-8))
for z in [-43,-31,-19]:s=s.cut(B(419,429,32,38,z-1.5,z+1.5))
for j in [-10,10]:
 s=s.cut(camShape(C(1.7,7,[-6,0,j],X)))
 bolt(6,3,8,pt(-5,0,j),-R(-30),5)
assert len(s.Solids())==1
put(6,'A02_Mount',s,'EAA044')
c=camShape(B(0,23,-21,21,-21,21))
for j in [-10,10]:c=c.cut(camShape(C(1.25,5,[-1,0,j],X)))
def purchased(i,n,s,col,wt,role='product'):
 put(i,n,s,col,role=role,rho=wt*1000/s.Volume())
purchased(6,'REF_D405',c,'B7CAD0',60)
# Illustrative lens centers, not calibration
for j in [-9,9]:purchased(6,'REF_Lens'+str(j),camShape(C(4,.35,[23,0,j],X)),'122636',0)
purchased(6,'REF_USB',camShape(B(3,13,-7,7,-44,-21)),'263F55',6)
body=B(427.2,509.2,-13,13,-27.5,27.5)
for p in back:body=body.cut(C(1.25,7,p+6*X,X))
body=fuse(body,C(6,7,[444,0,-27.5],-Z))
purchased(6,'REF_PGE1526',body,'304155',300)
# both hands share one identical printed part, rotated 180 degrees about X
for sign in [1,-1]:
 offset=509.2*X+sign*18*Z
 tr=T(offset,Z*sign,X)
 slider=B(0,4.5,-7,7,-7,7)
 fing=fuse(B(4.5,8.5,-7,7,-6.5,10),B(8.5,54.5,-7,7,4,10))
 for j in [-4,4]:
  slider=slider.cut(C(1.25,3,[2,j,0],X))
  fing=fing.cut(C(1.7,6,[4,j,0],X))
  bolt(6,3,6,offset+8.5*X+j*Y,X,4)
 put(6,'REF_Slider',slider,'A5B9C5',tr,'slider',30*500/slider.Volume())
 put(6,'P01_Finger',fing,'15888D',tr,'print',1.15)
 put(6,'P02_Pad',B(32.5,54.5,-7,7,1,4),'263D4C',tr,'pad',1.2)
# Slot-mounted reusable cable bridge. 2 cable tie slots. Lower clamp bar.
for j in [52,105]:
 plate=B(-9,9,-17,17,33,37)
 foot=B(-9,9,-17,17,21,25)
 for r in [-9,9]:plate=plate.cut(B(-3,3,r-1.6,r+1.6,32,38))
 plate=plate.cut(C(1.7,6,[0,0,32]))
 foot=foot.cut(C(1.25,6,[0,0,20]))
 put(2,'P03_Bridge',plate,'147F85',T(j*X),'print',1.15)
 put(2,'A03_Clamp',foot,'84959F',T(j*X))
 bolt(2,3,16,j*X+37*Z,Z,12)


axes=A[1:]
def tf(p,z,q):
 x,y,w=z;h=np.array([[0,-w,y],[w,0,-x],[-y,x,0]])
 r=np.eye(3)+math.sin(q)*h+(1-math.cos(q))*(h@h)
 a=np.eye(4);a[:3,:3]=r;a[:3,3]=p-r@p;return a
def fk(q):
 tr=[np.eye(4)]
 for a,v in zip(axes,q):tr.append(tr[-1]@tf(a[:3,3],a[:3,2],math.radians(v)))
 return tr
home=[0,72,88,0,-31,0]
# Motion coordinates in mm. z = jaw axis, y = height. Width is pad-to-pad.
tcp=552.2*X
def geom(k,item,gap):
 i,n,c,a,r,m,v=item
 if r=='actuator':return proxies[k][2]
 s=move(parts[n],a)
 if r in ('slider','print','pad','screw') and i==6 and (r!='screw' or n=='S2_M3X6_G4'):
  s=s.translate((0,0,np.sign(v[2])*(gap-38)/2))
 return s
def slide(item,gap):
 i,n,c,a,r,m,v=item
 return (np.sign(v[2])*(gap-38)/2 if i==6 and (r in ('slider','print','pad') or n=='S2_M3X6_G4') else 0)
def cables(ts):
 def mp(i,*p):return (ts[i]@[*p,1.])[:3]
 def smooth(p,steps=3):
  p=np.asarray(p,float);p=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]])
  u=np.linspace(0,1,9,endpoint=False)[:,None]
  mat=np.hstack([(1-u)**3,4-6*u*u+3*u**3,1+3*u+3*u*u-3*u**3,u**3])/6
  return np.vstack([mat@p[i:i+4] for i in range(len(p)-3)]+[p[-2]])
 nodes=[(0,-180,-120,-116),(0,-5,-120,-116),(1,0,-65,-75),(1,0,0,-72),(2,0,76,-72),(2,0,76,49),(2,34,-5,51),(2,118,-5,51),(2,160,0,54),(3,150,68,62),(3,212,73,13),(3,244,51,17),(3,278,53,15),(4,320,56,0),(4,323,80,-85),(5,304,0,-83),(5,357,-9,-64),(5,385,25,-47)]
 path=smooth([mp(*n) for n in nodes])
 def near(i,*p):
  a=mp(i,*p)
  return path[np.linalg.norm(path-a,axis=1).argmin()]
 branches=[
 [near(0,0,-120,-116),[0,-164,-105],[0,-164,-58],[0,-169,-19],[11,-170,5],[18,-166,10]],
 [near(1,0,-11,-69),mp(1,13,-12,-68),mp(1,18,-10,-56),mp(1,18,-10,-45.5)],
 [near(2,160,0,54),mp(2,159,-32,55),mp(2,160,-44,36),mp(2,160,-41,19),mp(2,160,-30,15.5)],
 [near(3,244,51,17),mp(3,245,54,-16),mp(3,246,24,-45),mp(3,246,5,-40),mp(3,246,0,-29.5)],
 [near(4,320,20,-60),mp(4,320,1,-66),mp(4,320,-35,-55),mp(4,320,-46,-24),mp(4,320,-30,-14)],
 [path[-1],mp(5,376,12,-56),mp(5,375,0,-48),mp(5,375,0,-29.5)]]
 # Wrist service loops, USB and gripper signal/power separate at the split
 def loop(end,v):
  t=np.linspace(0,1,49)[:,None];u=1-t
  a=path[-1];b=mp(6,*end)
  return u**3*a+3*u*u*t*(a-v*ts[5][:3,2])+3*u*t*t*(b-v*ts[6][:3,2])+t**3*b
 return [path]+[smooth(b) for b in branches[:6]]+[loop([444,0,-34.5],48),loop(pt(8,0,-44),48)]
names=['Trunk','J1','J2','J3','J4','J5','J6','PGE','USB']
radii=[6]+[1.95]*6+[2.5,2.5]
def harness():
 for p,r in zip(cables(fk(home)),radii):
  length=np.linalg.norm(np.diff(p,axis=0),axis=1).sum()
  for stride in [3,1,2,4,6]:
   for frenet in [True,False]:
    try:
     e=cq.Edge.makeSpline([cq.Vector(*v) for v in np.vstack([p[:-1:stride],p[-1]])],tol=1e-5)
     z=cq.Solid.sweep(cq.Wire.makeCircle(r,tuple(p[0]),e.tangentAt(0)),[],e,True,frenet)
     if z.isValid() and abs(z.Volume()/(pi*r*r*length)-1)<.05:break
    except Exception:pass
   else:continue
   break
  else:raise ValueError('wire '+str(length))
  yield z
def export():
 ts=fk(home)
 for n,s in parts.items():
  if n.startswith('P0'):
   Path('Print').mkdir(exist_ok=True)
   b=s.BoundingBox()
   s.translate((-b.xmin,-b.ymin,-b.zmin)).exportStl('Print/'+n+'.stl',.035,.12)
 def color(c):return cq.Color(*[int(c[j:j+2],16)/255 for j in (0,2,4)])
 arm=cq.Assembly(name='SixAxis');hand=cq.Assembly(name='Wrist')

 for k,item in enumerate(instances):
  i,n,c,a,r,m,v=item
  obj=geom(k,item,38)
  arm.add(move(obj,ts[i]),name=f'L{i}_{k}_{n}',color=color(c))
  if i==6:hand.add(obj,name=f'{k}_{n}',color=color(c))
 wire=list(harness())
 for j,o in enumerate(wire):
  print(names[j],o.isValid(),round(o.Volume()))
  arm.add(o,name='Route_'+names[j],color=color('1885A2' if j==8 else 'DD6E26'))

 arm.save('Arm.step');hand.save('Wrist.step')
 with open('BOM.csv','w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(['标识','数量','组','模型用途','单重估值_g'])
  for n in dict.fromkeys(t[1] for t in instances):
   a=[t for t in instances if t[1]==n];w.writerow([n,len(a),'/'.join(sorted(set('L'+str(t[0]) for t in a))),a[0][4],round(a[0][5],2)])
if __name__=='__main__':export()
