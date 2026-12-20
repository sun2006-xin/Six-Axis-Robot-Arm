"""Two-candidate local planner and an independent supervised IK surrogate benchmark."""
from cell import *
from trimesh.collision import CollisionManager
cache()
# Obstacle on the table centered between the two stations, in mm (not part of tooling).
obs=B(190,276,-175,-110,-18,18)
room=CollisionManager();room.add_object('keepout',mesh(obs))
moving=[(i,n,mesh(s)) for i,n,c,s,r in objects() if 0<i<=8 or i==10]
summary={}
for plan in ['direct','lift']:
 rows=[]
 for k in range(145):
  t=5+k/24
  if plan=='lift':ts=pose(t)
  else:
   u=(t-5)/6;w=u**3*(10-15*u+6*u*u);yaw=-24+48*w
   ts=fk(m.pick+(m.place-m.pick)*w)
   ts.extend([ts[6]@T(-12*Z),ts[6]@T(12*Z),np.eye(4),T(m.target(yaw))@tf(np.zeros(3),Y,radians(yaw))])
  hits=[n for i,n,b in moving if room.in_collision_single(b,transform=ts[i])]
  rows.append([t,int(bool(hits)),','.join(hits)])
 with open('obstacle_'+plan+'.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow(['s','hit','parts']);w.writerows(rows)
 summary[plan]=sum(r[1] for r in rows)
summary['selected']=next((k for k in ['direct','lift'] if not summary[k]),'STOP')
# Fit a local quadratic function mapping table target XY to 6 axis angles, not used for actuation.
rng=np.random.default_rng(6305)
def features(p):
 x,y=(p[0]-215)/35,p[2]/100
 return np.array([1,x,y,x*x,x*y,y*y])
examples=[]
for k in range(1750):
 point=m.target(rng.uniform(-29,29),rng.uniform(211,234))
 try:q=m.inverse(point)
 except ValueError:continue
 examples.append((point,q))
X0=np.array([features(p) for p,q in examples]);labels=np.array([q for p,q in examples])
coef=np.linalg.lstsq(X0[:1200],labels[:1200],rcond=None)[0]
np.savetxt('ik_coefficients.csv',coef,delimiter=',')
err=[];reject=0
for p,q in examples[1200:]:
 pred=features(p)@coef
 try:m.check(pred)
 except ValueError:reject+=1;continue
 err.append(float(np.linalg.norm((fk(pred)[6]@[498.2,0,0,1])[:3]-p)))
summary.update(train=1200,test=len(examples)-1200,rejected=reject,median_mm=float(np.median(err)),max_mm=max(err))
print(summary)
Path('planner.json').write_text(json.dumps(summary,indent=2))

