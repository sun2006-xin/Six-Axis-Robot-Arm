from cell import *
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
def expected(u,v):
 i,n,r,_=parts[u];j,m,w,_=parts[v]
 if i==j:return True
 if i>j:return expected(v,u)
 if j==i+1 and r=='actuator' and (w=='frame' or (w=='screw' and v in [18,19,20,30,31,32,*range(38,44),49,50,51,57,58,59,65,66,67])):return True
 return False
cache()
obs=objects();M=CollisionManager()
solids=[mesh(s) for i,n,c,s,r in obs]
for k,b in enumerate(solids):M.add_object(str(k),b)
def bend(p):
 a=np.diff(p,axis=0);b=a[1:];a=a[:-1]
 norm=lambda v:np.linalg.norm(v,axis=1)
 return min(norm(a)*norm(b)*norm(a+b)/np.maximum(2*norm(np.cross(a,b)),1e-15))
def occlusion(p,ts,side=False):
 # ray from depth camera to target top; exclude fixture and target
 o=np.array([498,-125,0] if side else [205,423,0]);d=p-o; hits=[]
 for k,(i,n,c,s,r) in enumerate(obs):
  if i>=9:continue
  b=solids[k];R=ts[i][:3,:3].T;org=R@(o-ts[i][:3,3]);v=R@d
  slab=(b.bounds-org)/np.where(abs(v)<1e-10,1e-10,v)
  if max(0,slab.min(axis=0).max())>min(1,slab.max(axis=0).min()):continue
  a,e,f=b.triangles.transpose(1,0,2);e=e-a;f=f-a
  h=np.cross(v,f);dot=lambda a,b:(a*b).sum(axis=1);det=dot(e,h)
  w=np.where(abs(det)>1e-10,det,1);u=dot(org-a,h)/w;q=np.cross(org-a,e)
  vv=(q@v)/w;t=dot(f,q)/w
  if ((abs(det)>1e-10)&(u>=0)&(vv>=0)&(u+vv<=1)&(t>0)&(t<1)).any():hits.append(n)
 return hits
def pair(u,v):
 u,v=sorted([int(u),int(v)])
 if v<len(parts) and expected(u,v):return None
 i,n,*_=obs[u];j,l,*_=obs[v]
 if i==j:return None
 if (n.startswith('G04') and l=='Block'):return 'pad_contact'
 return n+'~'+l
def check(k):
 t=k/24;ts=pose(t);q,g=m.state(t)
 for j,(i,*_) in enumerate(obs):M.set_transform(str(j),ts[i])
 hits=[z for z in (pair(*p) for p in M.in_collision_internal(return_names=True)[1]) if z]
 arr=paths(ts);wire=[]
 for j,v in enumerate(arr):
  for index in M.in_collision_single(tube(v,radii[j]),return_names=True)[1]:wire.append(names[j]+'~'+obs[int(index)][1])
 tcp=ts[6]@[498.2,0,0,1];obj=ts[10][:3,3]
 sight=occlusion((ts[10]@[0,20,0,1])[:3],ts);side=occlusion(obj,ts,True)
 low=min((b.vertices@ts[i][1,:3]).min()+175+ts[i][1,3] for b,(i,*_) in zip(solids,obs) if 0<i<9)
 h=(solids[-1].vertices@ts[10][1,:3]).min()+175+obj[1]
 return [k,t,low,h,*tcp[:3],*obj,len(sight),','.join(sight),hits.count('pad_contact'),','.join(sorted(z for z in hits if z!='pad_contact')),','.join(sorted(wire)),len(side),*[surf(p) for p in arr],*[bend(p) for p in arr]]
rows=[check(k) for k in range(0,385,int(sys.argv[1]) if len(sys.argv)>1 else 1)]
with open('clearance.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('frame s arm_h block_h tx ty tz bx by bz blocked occluders pad_contacts body_hits wire_hits side_blocked'.split()+[n+'_mm' for n in names]+[n+'_bend' for n in names]);w.writerows(rows)
for i in (13,14):print(i,set(z for r in rows for z in r[i].split(',')))
print('min floor',min(r[2] for r in rows),min(r[3] for r in rows),'sight',[(r[1],r[11]) for r in rows if r[0]%48==0])
print('min radii',np.min([r[-11:] for r in rows],axis=0))
