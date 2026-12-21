from adapt import *
from test_motion import point,mesh,tube,bend,CollisionManager
def traces(ts):
 path=cables(ts)[:7]
 def loop(end,v,spread,h):
  t=np.linspace(0,1,65)[:,None];u=1-t
  a=path[0][-1];b=(ts[6]@[*end,1])[:3]
  return u**3*a+3*u*u*t*(a-v*ts[5][:3,2]+spread*ts[5][:3,1])+3*u*t*t*(b-h*ts[6][:3,2])+t**3*b
 def length(v):return np.linalg.norm(np.diff(v,axis=0),axis=1).sum()
 def service(end,v,spread,h,target):
  lo=.70;hi=1.38
  for k in range(16):
   scale=(lo+hi)/2;curve=loop(end,v*scale,spread,h*scale)
   if length(curve)<target:lo=scale
   else:hi=scale
  return curve
 return path+[service([453.1,14,-13],42,-5,72,127),service([463.2,63,-19.5],51,18,51,143)]
tags=names[:7]+['TTL','UVC']
if __name__=='__main__':
 w=CollisionManager();arm=CollisionManager();L=[]
 for k,t in enumerate(instances):
  if t[0]==6:continue
  arm.add_object(str(k),mesh(geom(k,t,38)));L.append((k,t[0]))
 init=pieces(79)
 for j,x in enumerate(init):w.add_object(str(j),mesh(x[1]))
 rows=[]
 for t in np.linspace(0,11,265):
  q=point(t);ts=fk(q[:6]);r=traces(ts)
  for k,i in L:arm.set_transform(str(k),ts[i])
  for j,(_,_,_,a,_) in enumerate(pieces(q[6])):w.set_transform(str(j),ts[6]@a)
  hits=[]
  for j in [7,8]:
   m=tube(r[j],radii[j])
   hits.extend(tags[j]+'~'+init[int(k)][0] for k in w.in_collision_single(m,return_names=True)[1])
   hits.extend(tags[j]+'~'+instances[int(k)][1] for k in arm.in_collision_single(m,return_names=True)[1])
  rows.append([1.5*t,*[np.linalg.norm(np.diff(v,axis=0),axis=1).sum() for v in r[7:]],*[bend(v) for v in r[7:]],','.join(sorted(hits))])
 print(Counter(v[-1] for v in rows));p=np.array([x[1:5] for x in rows]);print(p.min(0),p.max(0))
 with open('Analysis/routes.csv','w',newline='') as f:
  writer=csv.writer(f);writer.writerow(['time_s','TTL_mm','UVC_mm','TTL_minR','UVC_minR','hits']);writer.writerows(rows)
 ass=cq.Assembly(name='Cables_home')
 for j,(p,r) in enumerate(zip(traces(fk(home)),radii)):
  e=cq.Edge.makeSpline([cq.Vector(*v) for v in np.vstack([p[:-1:3],p[-1]])],tol=1e-5)
  z=cq.Solid.sweep(cq.Wire.makeCircle(r,tuple(p[0]),e.tangentAt(0)),[],e,True,True)
  assert z.isValid(),j
  addmodel(ass,j,tags[j],z,'138EB2' if j==8 else 'EC9231')
 ass.save('CAD/Harness_Home.step')
