import cadquery as cq, numpy as np,math, os, csv, sys, json
from pathlib import Path
from math import sin,cos,radians,pi
P=Path(sys.argv[1]);N=P/'Neutral'; S=P/'Simulation'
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
  if not (N/(n+'.step')).exists() or 'force' in sys.argv:shape.exportStep(str(N/(n+'.step')))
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
  r={4:3.5,3:2.75,2.5:2.25}[d];hexsize={4:3,3:2.5,2.5:2}[d]
  hexagon=cq.Workplane('XY',origin=(0,0,d*.42)).polygon(6,hexsize*2/3**.5).extrude(d).val()
  core={4:1.6,3:1.2,2.5:.98}[d]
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
l=out45(ring(23,5,6,P6,X),6,P6,X,Y)
l=cut(l,[C(1.7,8,p-X,X) for p in fan(4,19,45,P6,X,Y)])
frame(6,'06_Tool38',l,'ED942D')
for n,shape in parts.items():shape.exportBrep(n+'.brep')
for i,n,s in proxies:s.exportBrep(n+'.brep')
with open("items.csv","w",newline='') as f:
 for i,n,col,t,role,m,v in instances:csv.writer(f).writerow([i,n,col,role,*t[:3,:].flatten(),m,*v])
np.save('axes.npy',np.array(A[1:]))
print('done',len(instances),len(parts))
new=[]
for i,n,col,t,role,m,v in instances:
 if role=='actuator':
  new.extend([(i,n.replace("CM2_AK","SDR_")+"_Case",col,t,"stator",m*.85,v),(i+1,n.replace("CM2_AK","SDR_")+"_Out","AFBCC3",t,"rotor",m*.15,v)])
 else:new.append((i,n,col,t,role,m,v))
with open("release.csv","w",newline='') as f:
 for i,n,col,t,role,m,v in new:csv.writer(f).writerow([i,n,col,role,*t[:3,:].flatten(),m,*v])

