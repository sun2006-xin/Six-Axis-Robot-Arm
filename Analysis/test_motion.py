"""Offline discrete collision screen. No hardware communication. One segment = 1.5 s."""
from arm import *
import trimesh as tm
from trimesh.collision import CollisionManager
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
def bend(p):
 a=np.diff(p,axis=0);b=a[1:];a=a[:-1]
 norm=lambda v:np.linalg.norm(v,axis=1)
 return min(norm(a)*norm(b)*norm(a+b)/np.maximum(2*norm(np.cross(a,b)),1e-15))
def mesh(s):
 v,f=s.tessellate(.08,.19);return tm.Trimesh(vertices=[x.toTuple() for x in v],faces=f,process=False)
def inv(yaw,h=-146,R=262,b=-74):
 u=R-232.2*cos(radians(b));v=h-232.2*sin(radians(b))
 e=math.degrees(math.acos(math.hypot(u,v)/320));a=math.degrees(math.atan2(v,u))+e
 return [yaw,a,2*e,0,b-a+2*e,0]
def lift(yaw):
 q=inv(yaw);q[1]+=13;return q
way=np.array([[*home,38],[10,74,91,12,-35,18,38],[*lift(-20),38],[*inv(-20),38],[*inv(-20),24],[*lift(-20),24],[*lift(20),24],[*inv(20),24],[*inv(20),38],[*lift(20),38],[-10,74,91,-12,-35,-18,38],[*home,38]])
def point(t):
 i=min(int(t),len(way)-2);u=t-i
 return way[i]+(way[i+1]-way[i])*u**3*(10-15*u+6*u*u)
def load(ts):
 tau=np.zeros(6);w=0;com=np.zeros(3)
 items=[(i,m,v) for i,n,c,a,r,m,v in instances]+[(6,100,tcp)]+[(i,35,p) for i,p in enumerate([O,X*80,X*215,X*295,X*371,X*436],1)]
 for i,m,v in items:
  x=(ts[i]@[*v,1])[:3];w+=m;com+=x*m
  for j in range(i):
   tr=ts[j]@axes[j];tau[j]+=np.cross(x-tr[:3,3],-Y*m*9.80665e-6)@tr[:3,2]
 return abs(tau),com/w,w
def expected(u,v):
 # Ignore rigid-group pairs and the six actuator/output interfaces.
 # Output screw indices correspond to this specific instance order.
 i,n,c,a,r,*_=instances[u];j,m,_,_,w,*_=instances[v]
 if i==j:return True
 if i>j:return expected(v,u)
 return j==i+1 and r=='actuator' and (w=='frame' or (w=='screw' and v in [18,19,20,30,31,32,*range(38,44),49,50,51,57,58,59,65,66,67]))
M=CollisionManager()
solids=[mesh(geom(k,x,38)) for k,x in enumerate(instances)]
for k,b in enumerate(solids):M.add_object(str(k),b)
def obj(t,ts):
 pick=fk(inv(-20))[6]
 tool=T((pick@[*tcp,1])[:3]-9*Y)
 return fk(inv(20))[6]@np.linalg.inv(pick)@tool if t>7 else tool if t<4 else ts[6]@np.linalg.inv(pick)@tool
cylinder=mesh(C(12,64,-32*Y,Y))
def check(t):
 q=point(t);ts=fk(q[:6]);gap=q[-1];low=999
 for j,item in enumerate(instances):
  i=item[0];a=ts[i]@T(slide(item,gap)*Z)
  M.set_transform(str(j),a)
  if i:low=min(low,np.min(solids[j].vertices@a[1,:3])+a[1,3]+187)
 hits=[]
 for p in M.in_collision_internal(return_names=True)[1]:
  u,v=sorted(map(int,p))
  if not expected(u,v):hits.append(instances[u][1]+'~'+instances[v][1])
 arr=cables(ts);wire=[]
 for j,v in enumerate(arr):
  for index in M.in_collision_single(tube(v,radii[j]),return_names=True)[1]:wire.append(names[j]+'~'+instances[int(index)][1])
 target=obj(t,ts)
 contact=[instances[int(k)][1] for k in M.in_collision_single(cylinder,transform=target,return_names=True)[1]]
 height=(cylinder.vertices@target[1,:3]).min()+target[1,3]+187
 tau,com,w=load(ts)
 return [t,*q,low,*(ts[6]@[*tcp,1])[:3],','.join(sorted(hits)),','.join(sorted(wire)),*tau,com[0],com[2],*[np.linalg.norm(np.diff(p,axis=0),axis=1).sum() for p in arr],*[bend(p) for p in arr],height,','.join(sorted(contact))]
def report(N):
 rows=[check(t) for t in np.linspace(0,len(way)-1,(len(way)-1)*N+1)]
 with open('checks.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow('segment j1 j2 j3 j4 j5 j6 gap moving_h tcpX tcpY tcpZ rigid wire g1 g2 g3 g4 g5 g6 cx cz'.split()+[n+'_mm' for n in names]+[n+'_bend' for n in names]+['bottom','object_hits']);w.writerows(rows)
 print('poses',len(rows),inv(0),lift(0),load(fk(home))[-1])
 for i in (12,13):print(i,set(z for r in rows for z in r[i].split(',')))
 print('object',set(r[-1] for r in rows),min(r[-2] for r in rows));print('min floor',min(r[8] for r in rows))
 x=np.array([r[14:-2] for r in rows]);print('max',x.max(0).round(2),'min',x.min(0).round(2))
if __name__=='__main__':report(int(sys.argv[1]) if len(sys.argv)>1 else 24)
