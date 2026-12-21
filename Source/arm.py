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
P1=-95*Y;P2=25*Z;P3=170*X-29.5*Z;P4=282*X;P5=320*X+22.2*Z;P6=411.2*X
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
b=fuse(ring(72,30,8,P1-56.5*Y,Y),ring(55,41,45.5,P1-48.5*Y,Y),ring(58,50,10.1,P1-3*Y,Y))
b=b.cut(C(46.4,3,P1-5.7*Y,Y))
b=rear60(b,0,P1,Y)
b=cut(b,[C(3.3,12,p,Y) for p in fan(6,63,0,P1-58*Y,Y)])
b=b.cut(B(-10,10,-141,-110,-60,-39))
# Peripheral mounting feet below the protruding controller
b=fuse(b,ring(72,54,23.5,P1-80*Y,Y))
b=cut(b,[C(3.3,35,p,Y) for p in fan(6,63,0,P1-81*Y,Y)])
b=b.cut(B(-12,12,-175,-151,-74,-52))
frame(0,'00_BearingBase',b,'293E50')
put(0,'S2_61816_Outer',ring(50,46.8,10,P1-3*Y,Y),'8B99A6',role='bearing',rho=7.85)
put(1,'S2_61816_Inner',ring(43.2,40,10,P1-3*Y,Y),'8797A6',role='bearing',rho=7.85)
put(0,'S2_61816_Seal',ring(46.7,43.3,9,P1-2.5*Y,Y),'25272A',role='bearing',rho=2)
# Yaw rotor and shoulder bracket
l=fuse(C(40,7,P1,Y),ring(40,29.5,3.1,P1-3.1*Y,Y),C(42.5,3,P1+7*Y,Y),C(53,7,P1+10*Y,Y),B(-24,24,-78,0,-31.5,-23.5),C(41,8,-31.5*Z))
l=l.cut(C(30,12,-33*Z))
l=rear60(out60(l,1,P1,Y,17),1,P2,Z)
l=l.cut(C(6,20,P1-Y,Y))
frame(1,'01_Turntable',l,'35738A')
# Shoulder arm rises to elbow carrier
l=fuse(oblong(P2,P2+170*X,21,8,Z),C(25,8,P2),C(30,8,P2+170*X))
l=out60(l,2,P2,Z,8)
l=holes(l,2,fan(4,23.5,45,170*X+25*Z),Z,3,12,8,8)
l=l.cut(C(6,10,P2-Z)).cut(C(8,10,170*X+24*Z))
l=l.cut(oblong(39*X+24*Z,116*X+24*Z,10,10,Z))
frame(2,'02_Upper170',l,'E0E8EC')
# Elbow output includes three locating pins
l=fuse(C(23,7,P3,-Z),B(170,236.8,-20,20,-36.5,-29.5),B(230.8,236.8,-20,20,-29.5,0),C(29,6,230.8*X,X))
l=holes(l,3,fan(6,13.5,30,P3,-Z),-Z,3,10,7,7)
l=cut(l,[C(2.12,3.6,p+Z,-Z) for p in fan(3,12,60,P3,-Z)])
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
from stops import limiters
spec=limiters(globals())
# flat table plate, M6 tapped through, M8 through holes for table
b=B(-100,100,-187,-175,-90,90)
b=cut(b,[C(4.5,15,i*85*X-188*Y+j*75*Z,Y) for i in [-1,1] for j in [-1,1]])
for p in fan(6,63,0,-175*Y,Y):
 b=b.cut(C(2.5,14,p+Y,-Y))
 bolt(0,6,40,p+31.5*Y,Y,31.5)
put(0,'A01_Bench',b,'84959F')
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
home=[0,68,88,0,-31,0]
# Motion coordinates in mm. z = jaw axis, y = height. Width is pad-to-pad.
tcp=552.2*X
def geom(k,item,gap):
 if item[4]=='actuator':return proxies[k][2]
 return move(parts[item[1]],item[3])
def cables(ts):
 def mp(i,*p):return (ts[i]@[*p,1.])[:3]
 def smooth(p,steps=3):
  p=np.asarray(p,float);p=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]])
  u=np.linspace(0,1,9,endpoint=False)[:,None]
  mat=np.hstack([(1-u)**3,4-6*u*u+3*u**3,1+3*u+3*u*u-3*u**3,u**3])/6
  return np.vstack([mat@p[i:i+4] for i in range(len(p)-3)]+[p[-2]])
 nodes=[(0,-180,-120,-116),(0,-5,-120,-116),(1,0,-65,-75),(1,0,0,-72),(2,0,76,-72),(2,0,76,49),(2,34,-5,51),(2,118,-5,51),(2,170,0,54),(3,160,68,62),(3,212,73,13),(3,244,51,17),(3,278,53,15),(4,320,56,0),(4,323,80,-85),(5,304,0,-83),(5,357,-9,-64),(5,385,25,-47)]
 path=smooth([mp(*n) for n in nodes])
 def near(i,*p):
  a=mp(i,*p)
  return path[np.linalg.norm(path-a,axis=1).argmin()]
 branches=[
 [near(0,0,-120,-116),[0,-164,-105],[0,-164,-58],[0,-169,-19],[11,-170,5],[18,-166,10]],
 [near(1,0,-11,-69),mp(1,13,-12,-68),mp(1,18,-10,-56),mp(1,18,-10,-45.5)],
 [near(2,170,0,54),mp(2,169,-32,55),mp(2,170,-52,37),mp(2,170,-48,12),mp(2,170,-30,15.5)],
 [near(3,244,51,17),mp(3,245,54,-16),mp(3,246,24,-45),mp(3,246,5,-40),mp(3,246,0,-29.5)],
 [near(4,320,20,-60),mp(4,320,1,-66),mp(4,320,-35,-55),mp(4,320,-46,-24),mp(4,320,-30,-14)],
 [path[-1],mp(5,370,14,-60),mp(5,366,-5,-53),mp(5,375,-8,-39),mp(5,375,0,-29.5)]]
 # Wrist service loops, USB and gripper signal/power separate at the split
 def loop(end,v):
  t=np.linspace(0,1,49)[:,None];u=1-t
  a=path[-1];b=mp(6,*end)
  return u**3*a+3*u*u*t*(a-v*ts[5][:3,2])+3*u*t*t*(b-v*ts[6][:3,2])+t**3*b
 def cubic(points):
  a,b,c,d=points
  t=np.linspace(0,1,49)[:,None];u=1-t
  return a*u**3+3*b*t*u*u+3*c*t*t*u+d*t**3
 bb=[smooth(b) for b in branches[:6]]
 bb[2]=cubic([branches[2][0],mp(2,170,-55,55),mp(2,170,-55,15.5),branches[2][-1]])
 bb[4]=smooth(branches[4])
 bb[5]=cubic([branches[5][0],mp(5,379,10,-48),mp(5,375,0,-42),branches[5][-1]])
 return [path]+bb+[loop([454.2,0,-21.15],50),loop([463.2,63,-19.5],51)]
names=['Trunk','J1','J2','J3','J4','J5','J6','TTL','UVC']
radii=[6]+[1.95]*6+[2.5,2.5]
