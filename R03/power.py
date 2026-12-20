from cell import *

g=9.80665
# Estimate using vendor mass, 85/15 split for case/rotor; placeholder centers at catalog midpoints
from collections import defaultdict
def props():
 pts=[];groups=[];masses=[]
 for row in csv.reader(open('release.csv')):
  i,n,col,role,*data=row
  mass=float(row[-4])/1000;pt=np.array(row[-3:],float)
  if role in ('rotor','stator'):
   j=int(i)+(role=='stator');a=axes[j-1];end=a[:3,3];z=a[:3,2]
   mid=pt.copy();rot=end-z*4
   pt=(mid-.15*rot)/.85 if role=='stator' else rot
  pts.append(pt);masses.append(mass);groups.append(int(i))
 return np.array(pts),np.array(masses),np.array(groups)
pos,ms,ids=props()
cache()
ms[-1]=tool.Volume()*2.7e-6
centers=list(pos);mass=list(ms);idx=list(ids)
for i,n,c,s,r in extra:
 if i>=9:continue
 centers.append(s.Center().toTuple());mass.append(weights[n]/1000);idx.append(i)
# 120 g assumed distributed cable allowance
for i,p in enumerate([[0,0,0],[80,0,30],[207,0,-25],[305,0,0],[360,0,0],[423,0,-35]],1):
 centers.append(p);mass.append(.02);idx.append(i)
centers.append([498.2,0,0]);idx.append(6);mass.append(weights['Block']*.001)
idx=np.array(idx);mass=np.array(mass);p=np.c_[centers,np.ones(len(mass))]
def moment(ts):
 a=np.asarray(ts);rr=(a[idx]@p[:,:,None])[:,:3,0]*.001;arms=[]
 for j in range(6):
  ref=a[j]@axes[j]
  arms.append(np.cross(ref[:3,2],rr-ref[:3,3]*.001)*(idx[:,None]>j))
 return rr,np.array(arms)
def load_estimate():
 time=np.arange(385)/24;dt=1/24
 pos,arms=map(np.array,zip(*(moment(pose(t)) for t in time)))
 v=np.gradient(pos,dt,axis=0);acc=np.gradient(v,dt,axis=0)
 q=np.radians([m.state(t)[0] for t in time])
 om=np.gradient(q,dt,axis=0)
 masses=np.tile(mass,(len(q),1));masses[(time<5)|(time>11),-1]=0
 torque=np.einsum('tjic,tic,ti->tj',arms,acc+[0,g,0],masses)
 flat=fk(np.zeros(6))+[T(-20*Z),T(20*Z)]
 hold=np.einsum('jic,c,i->j',moment(flat)[1],[0,g,0],mass)
 watts=torque*om;channels=[]
 results={'moving_kg_excl_base':mass[idx!=0].sum(),'flat_Nm':hold.tolist(),'path_abs_Nm':abs(torque).max(0).tolist(),'max_speed_deg_s':np.degrees(abs(om)).max(0).tolist()}
 # Illustrative electrical model only. Includes assumed idle loads, not motor winding losses.
 for volt,sl,base in [(48,slice(0,2),10),(24,slice(2,6),42)]:
  pp=watts[:,sl]
  mot=np.maximum(0,pp).sum(1)/.65+base
  ret=-np.minimum(0,pp).sum(1)*.6
  channels.extend([mot,ret])
  results[str(volt)]={'model_peak_input_W':float(max(mot)),'model_peak_return_W':float(max(ret)),'return_J':float(np.sum(ret)*dt),'return_no_loss_J':float(np.sum(ret)*dt/.6)}
 out=np.column_stack([time,torque,watts,*channels])
 np.savetxt('loads.csv',out,delimiter=',',header='s,'+','.join(['J%d_Nm'%j for j in range(1,7)]+['J%d_W'%j for j in range(1,7)]+['in48_W','regen48_W','in24_W','regen24_W']),fmt='%.6g',comments='')
 Path('power.json').write_text(json.dumps(results,indent=2));print(results)
load_estimate()
