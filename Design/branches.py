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

ts=fk(home);path=route(ts)
def mp(i,*p):return (ts[i]@[*p,1])[:3]
def near(i,*p):
 a=mp(i,*p)
 return path[np.linalg.norm(path-a,axis=1).argmin()]
branches=[
[path[0],[0,-169,-19],[11,-170,5],[18,-166,10]],
[near(1,0,-11,-59),[10,-12,-58],[18,-10,-52],[18,-10,-45.5]],
[near(2,160,0,49),mp(2,159,-27,49),mp(2,160,-36,36),mp(2,160,-36,19),mp(2,160,-30,15.5)],
[near(3,244,39,15),mp(3,245,40,-16),mp(3,246,19,-37),mp(3,246,5,-36),mp(3,246,0,-29.5)],
[near(4,320,20,-45),mp(4,320,1,-58),mp(4,320,-30,-49),mp(4,320,-40,-24),mp(4,320,-30,-14)],
[path[-1],mp(5,382,14,-36),mp(5,376,4,-36),mp(5,375,0,-29.5)]]
import json
record=[]
for k,b in enumerate(branches,1):
 t=cq.Edge.makeSpline([cq.Vector(*x) for x in b])
 w=cq.Wire.makeCircle(1.95,tuple(b[0]),t.tangentAt(0))
 q=cq.Solid.sweep(w,[],t,True,False)
 print(k,q.isValid(),round(t.Length(),2))
 hits=[]
 for i,n,r,s in parts:
  u=move(s,ts[i]);a=q.BoundingBox();bt=u.BoundingBox()
  if any(getattr(a,j+'max')<getattr(bt,j+'min') or getattr(a,j+'min')>getattr(bt,j+'max') for j in 'xyz'):continue
  if q.intersect(u).Volume()>.0001:hits.append(n)
 print(hits)
 if q.isValid() and not hits:q.exportStep(str(D/'Neutral'/('R2_Tap_J%d.step'%k)))
 record.append(dict(axis=k,length_mm=t.Length(),waypoints_mm=np.array(b).tolist(),static_hits=hits))
json.dump(dict(trunk=path.tolist(),branches=record),open(S/'loom.json','w'),indent=1)

