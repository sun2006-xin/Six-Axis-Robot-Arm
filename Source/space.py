from rigid import *
from scipy.stats import qmc
import math
# conservative servo range for testing, degrees
small=np.array([[-22,22],[62,83],[85,102],[-14,14],[-51,-26],[-19,19]])
wide=np.array([[a+4,b-4] for _,_,a,b,*_ in spec])
parts0=allitems(38)
bodies=[mesh(v) for i,n,v,a,c in parts0]
cm=CollisionManager()
for k,b in enumerate(bodies):cm.add_object(str(k),b)
def scan(q,g):
 ts=fk(q);items=allitems(g);a=[ts[i]@v for i,n,o,v,c in items]
 low=1e5
 for k,t in enumerate(a):
  cm.set_transform(str(k),t)
  if items[k][0]!=0:low=min(low,np.min(bodies[k].vertices@t[1,:3])+t[1,3]+187)
 issues=[]
 for u,v in cm.in_collision_internal(return_names=True)[1]:
  h,k=sorted([int(u),int(v)])
  i,n,vs,_,_=items[h];j,l,ws,_,_=items[k]
  if i==j:continue
  if n.startswith('CM2') and j==i+1 and l.startswith('S2_'):continue
  if n.startswith('S2_61816') and l.startswith('S2_61816'):continue
  if i==0 and n=='S2_00_BearingBase' and l=='S2_61816_Inner':continue
  issues.append(n+'~'+l)
 return low,','.join(sorted(issues))
with open('Analysis/space.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('range J1 J2 J3 J4 J5 J6 gap minHeight_mm candidates'.split())
 for name,ranges in [('planned',small),('explore',wide)]:
  cnt=Counter();below=0;y=999
  for t in qmc.Sobol(7,seed=62).random_base2(10):
   q=ranges[:,0]+t[:6]*np.diff(ranges).ravel();g=8+71*t[-1]
   h,hit=scan(q,g);cnt.update([hit]);below+=int(h<0);y=min(y,h)
   w.writerow([name,*q,g,h,hit])
  print(name,cnt.most_common(8),below,y,flush=True)
