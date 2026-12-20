import cadquery as cq, numpy as np, csv,sys, itertools,math
from pathlib import Path
D=Path(sys.argv[1]);S=D/'Simulation'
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

import trimesh as tm
def mesh(s):
 v,f=s.tessellate(.075,.16);return tm.Trimesh(vertices=[x.toTuple() for x in v],faces=f,process=False)
from trimesh.collision import CollisionManager
manager=CollisionManager()
for k,(i,n,r,s) in enumerate(parts):manager.add_object(str(k),mesh(s))
def tube(points,r):
 v=np.diff(points,axis=0);v=v/np.linalg.norm(v,axis=1)[:,None]
 last=np.array([1.,0,0]);rings=[]
 for p,z in zip(points,np.vstack([v,v[-1]])):
  y=np.cross(z,last)
  if np.linalg.norm(y)<1e-4:y=np.cross(z,[0,1,0])
  y/=np.linalg.norm(y);last=np.cross(y,z)
  rings.extend([p+r*(last*math.cos(h*pi/6)+y*math.sin(h*pi/6)) for h in range(12)])
 a=np.arange(0,len(rings)-12);b=np.where(a%12==11,a-11,a+1)
 return tm.Trimesh(vertices=rings,faces=np.vstack([np.c_[a,b,b+12],np.c_[a,b+12,a+12]]),process=False)
from math import pi
def expected(u,v):
 i,n,r,_=parts[u];j,m,w,_=parts[v]
 if i==j:return True
 if i>j:return expected(v,u)
 if j==i+1 and r=='actuator' and (w=='frame' or (w=='screw' and v in [18,19,20,30,31,32,*range(38,44),49,50,51,57,58,59,65,66,67])):return True
 return False
def hits(t):
 for k,(i,n,r,s) in enumerate(parts):manager.set_transform(str(k),t[i])
 pairs=manager.in_collision_internal(return_names=True)[1]
 bad=[(int(u),int(v)) for u,v in sorted(pairs) if not expected(int(u),int(v))]
 path=route(t);h=tube(path,3)
 cb=manager.in_collision_single(h,return_names=True)[1]
 return bad,sorted([int(x) for x in cb]),float(np.linalg.norm(np.diff(path,axis=0),axis=1).sum()),manager.min_distance_single(h)
allhits={};rows=[]
for k in range(int(sys.argv[2])+1):
 ti=k*16/int(sys.argv[2]);q=trajectory(ti);t=fk(q)
 bad,cb,length,gap=hits(t)
 key=str((bad,cb))
 if key not in allhits:print('contact',k,key)
 allhits[key]=allhits.get(key,0)+1
 rows.append([ti,*q,*((t[-1]@[477.2,0,0,1])[:3]),len(bad),len(cb),length,gap,str(bad),str(cb)])
with open(S/'path.csv','w',newline='') as f:
 c=csv.writer(f);c.writerow('time_s J1_deg J2_deg J3_deg J4_deg J5_deg J6_deg X_mm Y_mm Z_mm body_candidates wire_candidates route_mm wire_gap_mm body_pairs wire_parts'.split());c.writerows(rows)
print('hits',allhits,'length',np.min([r[12] for r in rows]),np.max([r[12] for r in rows]),'gap',min(r[13] for r in rows))

