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
from collections import defaultdict
def tess(s):
 v,f=s.tessellate(.09,.20);return tm.Trimesh(vertices=[x.toTuple() for x in v],faces=f,process=False)
# Public distribution of frozen R02. No supplier CAD is read here.
# M1..M6 are the stepped envelopes from design.py, already in zero-pose coordinates.
colors=[row[2] for row in items]
folder=D/'Robot'/'meshes'
folder.mkdir(exist_ok=True,parents=True)
groups=defaultdict(list)
assembly=cq.Assembly(name="Skydive_R02_Public")
poses=fk(home)
for (i,n,role,s),col in zip(parts,colors):
    groups[i,col].append(tess(s))
    name=n if role!='actuator' else f'Envelope_J{i+1}'
    rgb=[int(col[j:j+2],16)/255 for j in (0,2,4)]
    assembly.add(move(s,poses[i]),name=name,color=cq.Color(*rgb))
for (i,col),meshes in groups.items():
    tm.util.concatenate(meshes).export(str(folder/f'L{i}_{col}.stl'))
assembly.save(str(D/'Skydive_R02_Public.step'))
print(len(parts),'components,',len(groups),'visual meshes')
