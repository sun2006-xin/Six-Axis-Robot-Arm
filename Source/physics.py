"""SI units. Prescribed wrist trajectory, unconstrained object and force limited jaw dynamics."""
import mujoco as mj, numpy as np, csv, math, itertools,sys
from pathlib import Path
from functools import lru_cache
out=Path('Analysis');out.mkdir(exist_ok=True)
def xml(shape,mass,mu,dt,force,off,tipangle=0):
 jaws=''
 for i in [-1,1]:
  sign='L' if i<0 else 'R'
  jaws+=f"""<body gravcomp="1" pos="0 {i*.0205} 0">
    <joint name="{sign}" type="slide" axis="0 {-i} 0" range="-.001 .014" damping="2" armature=".035"/>
    <geom type="box" size=".007 .0015 .006" mass=".022" friction="{mu} .0002 .00001" />
   </body>"""
 obj='type="cylinder" size=".012 .032"' if shape=='round' else 'type="box" size=".012 .012 .032"'
 return f"""<mujoco>
 <compiler angle="radian"/>
 <option timestep="{dt}" gravity="0 0 -9.80665" integrator="implicitfast" cone="elliptic" impratio="10" iterations="100" tolerance="1e-10"/>
 <default><geom condim="4" solref=".003 1" solimp=".95 .99 .0005" friction="{mu} .0002 .00001"/></default>
 <worldbody>
  <geom type="plane" size=".6 .6 .02" friction=".45 .001 .0001"/>
  <body name="stage" gravcomp="1">
   <inertial pos="0 0 0" mass="1000" diaginertia="1000 1000 1000"/>
   <joint type="slide" axis="1 0 0"/><joint type="slide" axis="0 1 0"/><joint type="slide" axis="0 0 1"/>
   <joint type="hinge" axis="0 0 1"/><joint type="hinge" axis="0 1 0"/>
   {jaws}
  </body>
  <body name="part" pos=".2461995 {-.0896093+off/1000} .03201"><freejoint/><geom {obj} mass="{mass/1000}" euler="0 0 {-math.radians(20)}"/></body>
 </worldbody>
 <equality><joint joint1="L" joint2="R" solref=".002 1"/></equality>
 <actuator><position joint="L" kp="6000" kv="26" forcerange="-{force} {force}"/><position joint="R" kp="6000" kv="26" forcerange="-{force} {force}"/></actuator>
 </mujoco>"""
@lru_cache(None)
def path(dt):
 t=np.arange(0,5.6,dt)
 def smooth(t0,l):
  u=np.clip((t-t0)/l,0,1);return u**3*(10-15*u+6*u*u)
 up=smooth(1.65,.8)-smooth(3.65,.8)
 yaw=np.deg2rad(-20+40*smooth(2.45,1.2))
 pitch=np.deg2rad(74-13*up)
 a=np.deg2rad(13*up)
 radius=.262*np.cos(a)+.146*np.sin(a)
 z=.187+.262*np.sin(a)-.146*np.cos(a)
 q=np.c_[radius*np.cos(yaw),radius*np.sin(yaw),z,yaw,pitch]
 vel=np.gradient(q,dt,axis=0)
 return t,q,vel,np.gradient(vel,dt,axis=0),.010*(smooth(.05,1.4)-smooth(4.5,1.05))
def run(shape='round',mass=100,mu=.35,force=4.,off=0,dt=.0005,trace=''):
 source=xml(shape,mass,mu,dt,force,off);m=mj.MjModel.from_xml_string(source);d=mj.MjData(m)
 times,q,vel,acc,ctrl=path(dt);rows=[];f=np.zeros(6);base=None
 for j,t in enumerate(times):
  d.qpos[:5]=q[j];d.qvel[:5]=vel[j];d.ctrl[:]=ctrl[j] if force>.0001 else 0
  d.qfrc_applied[:5]=1000*acc[j];mj.mj_step(m,d)
  if j%int(round(.005/dt)):continue
  a=d.xmat[1].reshape(3,3);p=d.xpos[-1].copy();rel=a.T@(p-q[j,:3])
  if base is None or t<=1.65:base=rel
  fn=[0.,0.];pen=0
  for k in range(d.ncon):
   pair=d.contact[k].geom
   if 3 not in pair:continue
   idx=int(pair[0] if pair[1]==3 else pair[1])
   if idx in (1,2):
    mj.mj_contactForce(m,d,k,f);fn[idx-1]+=f[0];pen=max(pen,-d.contact[k].dist*1000)
  rows.append([t,*(q[j,:3]*1000),*(p*1000),38-1000*sum(d.qpos[5:7]),*fn,1000*np.linalg.norm(rel-base),pen,d.xmat[-1,8],*d.xmat[-1]])
 r=np.array(rows);air=r[(r[:,0]>=2.45)&(r[:,0]<=3.64)]
 if trace:
  (out/(trace+'.xml')).write_text(source)
  with open(out/(trace+'.csv'),'w',newline='') as f:
   w=csv.writer(f);w.writerow('t tcpX tcpY tcpZ objX objY objZ gap FL FR drift_mm penetration_mm upright r00 r01 r02 r10 r11 r12 r20 r21 r22'.split());w.writerows(rows)
 drift=air[:,10].max();zmin=air[:,6].min();err=np.linalg.norm(r[-1,4:6]-q[-1,:2]*1000);both=np.mean(np.min(air[:,8:10],axis=1)>.1)
 ok=zmin>78 and drift<2 and err<3 and both>.98 and r[-1,12]>.96 and abs(r[-1,6]-32)<1 and r[:,11].max()<.3
 return [shape,mass,mu,force,off,dt,*np.round([zmin,drift,err,both,np.max(r[:,8:10]),r[:,11].max(),r[-1,12]],5).tolist(),bool(ok)]
if __name__=='__main__':
 cases=[('round',100,.35,4,0,.0005,'Lift'),('round',100,.35,.00001,0,.0005,'NoGrip'),('round',100,.06,4,0,.0005,'Slip'),('box',100,.35,4,0,.0005,'Box')]
 if len(sys.argv)>1:
  cases+=list(itertools.product(['round','box'],[50,100,150,200],[.15,.25,.35,.5],[2,4,6],[0,1], [.0005]))
  cases+=[('round',100,.35,4,0,h) for h in [.001,.00025]]
 with open(out/'grip.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow('shape mass_g mu limit_N offset_mm dt minAirZ_mm maxSlip_mm finalXYerr_mm bilateral maxN pen_mm upright pass'.split())
  for case in cases:
   row=run(*case);print(row,flush=True);w.writerow(row);f.flush()
