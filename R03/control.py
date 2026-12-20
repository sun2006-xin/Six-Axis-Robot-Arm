"""Numerical mock only. No communication or hardware commands."""
from motion import *
import json
# Six independent acceleration-limited joints, ideal velocity feedback.
def cycle(fault=None):
 q=home.copy();v=np.zeros(6);data=[];halt=False
 dt=.005;peak=0;released=False
 for k in range(3201):
  t=k*dt;ref,g=state(t)
  if k>=1460 and fault in ('stale','overcurrent','estop','overvoltage'):halt=True
  if k==1370:v[1]+=3
  # Simplified gravity-compensated position servo with velocity feed-forward.
  vel=(state(min(16,t+dt))[0]-ref)/dt
  cmd=-35*v if halt else 900*(ref-q)+57*(vel-v)
  if k%4==0:data.append([t,*q,*ref,*v,g,int(halt)])
  if not halt:peak=max(peak,float(np.max(abs(ref-q))))
  if k==2200 and not halt and max(abs(ref-q))<.2:released=True
  v=np.clip(v+np.clip(cmd,-170,170)*dt,-55,55)
  q=q+v*dt
  check(q)
 if not fault:
  with open(P/'closed_loop.csv','w',newline='') as f:
   w=csv.writer(f);w.writerow(['s']+[s+str(i+1) for s in ['angle_','ref_','speed_'] for i in range(6)]+['gap_ref','halt']);w.writerows(data)
 return dict(peak_before_stop_deg=peak,latched=halt,release_enabled=released,final_speed_deg_s=float(max(abs(v))))
# Solve an extrinsic transform using six synthetic depth fiducials with subpixel rounding.
world=np.array([[110,-175,-120],[270,-175,-140],[325,-175,90],[100,-175,130],[205,-105,0],[265,-135,20]],float)
samples=np.array([camera(p) for p in world])
def point(uvd):
 u,v,d=uvd;return np.array([(round(u)-320)*d/600,(round(v)-240)*d/600,d])
a=np.array([point(row) for row in samples])
U,S,Vh=np.linalg.svd((a-a.mean(0)).T@(world-world.mean(0)))
R=Vh.T@np.diag([1,1,np.sign(np.linalg.det(Vh.T@U.T))])@U.T
b=world.mean(0)-R@a.mean(0)
calibration=dict(R=R.tolist(),translation_mm=b.tolist(),rms_mm=float(np.linalg.norm(a@R.T+b-world)/len(a)**.5))
out={str(f or 'normal'):cycle(f) for f in [None,'stale','overcurrent','estop','overvoltage']}
for name,fn in [('lost',lambda:detect(np.zeros((480,640,3)),np.zeros((480,640)))),('unreachable',lambda:inverse([900,0,0]))]:
 try:fn()
 except ValueError as e:out[name]=str(e)
out['camera']=calibration
out['synthetic_error_mm']=float(np.linalg.norm(estimate-start))
print(out)
(P/'controls.json').write_text(json.dumps(out,indent=2))
