from adapt import *
from trimesh.collision import CollisionManager
def mesh(s):
 v,f=s.tessellate(.035,.1)
 return tm.Trimesh(vertices=[x.toTuple() for x in v],faces=f,process=False)
def scan(gear,racks,a,b,path):
 M=CollisionManager()
 for j,r in enumerate(racks):M.add_object(str(j),mesh(r))
 mesh0=mesh(gear)
 rows=[]
 for g in np.linspace(a,b,401):
  d=(g-81)/2
  M.set_transform('0',T(X*d));M.set_transform('1',T(-X*d))
  t=tf(O,Z,d/7.2)
  rows.append([g,M.in_collision_single(mesh0,transform=t),M.min_distance_single(mesh0,transform=t)])
 with open(path,'w',newline='') as f:
  w=csv.writer(f);w.writerow(['gap','hit','clearance']);w.writerows(rows)
 print(path,len(rows),sum(v[1] for v in rows),min(v[2] for v in rows),max(v[2] for v in rows))
scan(S[3],[F['RackR'],move(F['RackR'],tf(O,Z,pi))],8,79,'Analysis/gear.csv')
