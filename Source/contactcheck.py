"""Replay the freely simulated body in the CAD wrist, excluding only the friction pads."""
from rigid import *
from optimize import ik
import trimesh as tm
import math
a,e,w=ik(170,150,262,-146,-74)
cm=CollisionManager()
for j,(n,v,c,m,g) in enumerate(pieces(38)):
 if n!='B9_GripPad':cm.add_object(str(j),mesh(v))
with open('Analysis/object_clearance.csv','w',newline='') as output:
 csvout=csv.writer(output);csvout.writerow(['case','s','mm','nearest','pad_center_error_mm'])
 for tag in ['Lift','Box','Slip','NoGrip']:
  obj=tm.creation.box([24,24,64]) if tag=='Box' else tm.creation.cylinder(12,64,sections=128)
  # MuJoCo geom rotates -20 deg relative to the logged body (xmat).
  obj.apply_transform(tm.transformations.rotation_matrix(math.radians(-20),[0,0,1]))
  data=np.loadtxt('Analysis/'+tag+'.csv',delimiter=',',skiprows=1)
  low=999;err=0;middles={j:np.r_[s.Center().toTuple(),1] for j,(n,s,c,m,group) in enumerate(pieces(38)) if n=='B9_GripPad'}
  for r in data:
   t,x,y,z,u,v,h,g,*_=r
   yaw=math.degrees(math.atan2(y,x))
   lift=math.degrees(math.asin((z-187)/math.hypot(262,146))+math.atan2(146,262))
   tr=fk([yaw,a+lift,e,0,w,0])[6]
   p=T(np.array([u,h-187,-v]));p[:3,:3]=np.array([[1,0,0],[0,0,1],[0,-1,0]])@r[-9:].reshape(3,3)
   nodes=pieces(g);pads=[]
   for j,(name,s,c,m,group) in enumerate(nodes):
    if name=='B9_GripPad':pads.append((tr@m@middles[j])[:3])
    else:cm.set_transform(str(j),m)
   d,n=cm.min_distance_single(obj,transform=np.linalg.inv(tr)@p,return_name=True)
   delta=np.linalg.norm(np.mean(pads,axis=0)-[x,z-187,-y])
   low=min(low,d);err=max(err,delta)
   csvout.writerow([tag,t,round(d,5),nodes[int(n)][0],round(delta,6)])
  print(tag,low,err,flush=True)
