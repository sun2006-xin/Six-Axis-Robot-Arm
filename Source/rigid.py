from adapt import *
from test_motion import mesh,point,CollisionManager,tube,bend
from routes9 import traces
from collections import Counter
def allitems(g):
 return [(i,n,proxies[k][2] if r=='actuator' else parts[n],T() if r=='actuator' else a,c) for k,(i,n,c,a,r,m,w) in enumerate(instances) if i!=6]+[(6,n,v,a,c) for n,v,c,a,r in pieces(g)]
def screen():
 obj=allitems(38)
 models=[mesh(x[2]) for x in obj];cm=CollisionManager()
 for k,b in enumerate(models):cm.add_object(str(k),b)
 seen={};wire=Counter();miny=999;rows=[]
 for t in np.linspace(0,11,265):
  q=point(t);ts=fk(q[:6]);nodes=allitems(q[6]);trans=[ts[i]@a for i,n,v,a,c in nodes]
  for k,z in enumerate(trans):cm.set_transform(str(k),z)
  low=min((m.vertices@z[1,:3]).min()+z[1,3]+187 for k,(z,m) in enumerate(zip(trans,models)) if obj[k][0]!=0)
  pairs=cm.in_collision_internal(return_names=True)[1]
  issues=[]
  for u,w in pairs:
   a,b=sorted([int(u),int(w)])
   i,n,v,_,_=obj[a];j,l,s,_,_=obj[b]
   if i==j==6:continue
   if n.startswith('CM2') and ('S2_M' in l or l.startswith('Limit_')):continue
   if i==j and (n.startswith(('S2_M','CSK')) or l.startswith(('S2_M','CSK'))):continue
   key=(a,b) if i==j else (a,b,*np.round((np.linalg.inv(trans[a])@trans[b])[:3].ravel(),8))
   if key not in seen:
    vol=move(v,trans[a]).intersect(move(s,trans[b])).Volume()
    seen[key]=vol
    if vol>1e-5:print('overlap',i,n,j,l,round(vol,4),round(t,2),flush=True)
   if seen[key]>1e-5:issues.append(n+'~'+l)
  wires=[];r=traces(ts)
  for j,p in enumerate(r):
   for k in cm.in_collision_single(tube(p,radii[j]),return_names=True)[1]:
    wires.append(str(j)+'~'+nodes[int(k)][1])
  wire.update(wires)
  rows.append([t,*q,low,','.join(sorted(issues)),','.join(sorted(wires)),*[bend(x) for x in r],*[np.linalg.norm(np.diff(x,axis=0),axis=1).sum() for x in r]])
 print(len(seen),wire,'min',min(r[8] for r in rows))
 with open('Analysis/screen.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow('segment j1 j2 j3 j4 j5 j6 opening low rigid wire'.split()+['R'+str(j) for j in range(9)]+['L'+str(j) for j in range(9)]);w.writerows(rows)
if __name__=='__main__':screen()
