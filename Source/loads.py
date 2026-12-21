"""Quasi-rigid inverse dynamics about prescribed axes. Excludes motor rotor reflected inertia and wire forces."""
from rigid import *
from scipy.spatial.transform import Rotation
from optimize import ik
from physics import path
def simulated():
 times,q,vel,command,ctrl=path(.005);a,e,w=ik(170,150,262,-146,-74)
 for t,(x,y,z,phi,b) in zip(times,q):
  yield t,[math.degrees(phi),a+74-math.degrees(b),e,0,w,0]
if __name__=='__main__':
 times,angles=zip(*simulated());ts=np.array([fk(q) for q in angles]);dt=.005
 mass=[];cc=[];inert=[]
 components=allitems(24)
 for i in range(1,7):
  info=[]
  for j,n,s,a,c in components:
   if i!=j:continue
   if n.startswith('CM2'):m={'CM2_AK60-39':.75,'CM2_AK45-36':.349,'CM2_AK45-10':.262}[n]
   elif n.startswith('B9_P') or n.startswith('B9_Jaw') or n.startswith('B9_Nail') or n.startswith('B9_Rack'):continue
   else:
    rho=2.7 if n.startswith(('S2_0','Retainer','B9_Adapter','A03')) else 1.1 if n.startswith(('P03','B9_Grip')) else 7.85
    m=s.Volume()*rho*1e-6
   center=(a@np.r_[s.Center().toTuple(),1])[:3]
   I=np.array(cq.Shape.matrixOfInertia(s))*m/s.Volume()
   info.append((m,center,a[:3,:3]@I@a[:3,:3].T))
  info.append((.035,A[i][:3,3],np.zeros((3,3))))
  if i==6:
   info.append((.210,np.array([482.,20,0]),np.diag([450.,480.,590.])))
   info.append((.100,tcp,np.diag([45.,45.,7.])))
  M=sum(m for m,x,I in info);g=sum(m*x for m,x,I in info)/M
  mass.append(M);cc.append(g);inert.append(sum(I+m*(np.eye(3)*np.dot(x-g,x-g)-np.outer(x-g,x-g)) for m,x,I in info)*1e-6)
 def d(v):return np.gradient(v,dt,axis=0,edge_order=2)
 def mv(a,b):return np.einsum('nij,nj->ni',a,b)
 tau=np.zeros((len(times),6));gravity=tau.copy()
 for j in range(6):
  u=ts[:,j+1];R=u[:,:3,:3];x=(u@np.r_[cc[j],1])[:,:3]*.001
  omega=d(R)@R.transpose(0,2,1);w=omega[:,[2,0,1],[1,2,0]]
  torque=d(mv(R@inert[j]@R.transpose(0,2,1),w))
  fg=mass[j]*np.array([0,9.80665,0]);F=fg+mass[j]*d(d(x))
  for i in range(j+1):
   origin=ts[:,i]@A[i+1];r=x-origin[:,:3,3]*.001;axis=origin[:,:3,2]
   tau[:,i]+=np.sum((torque+np.cross(r,F))*axis,axis=1);gravity[:,i]+=np.sum(np.cross(r,fg)*axis,axis=1)
 np.savetxt('Analysis/dynamics.csv',np.c_[times,angles,tau,gravity],delimiter=',',header='t,'+','.join(x+str(j) for x in ['deg','Nm','gravity'] for j in range(1,7)),comments='',fmt='%.7f')
 print('mass',mass,'dynamic',abs(tau).max(0),'gravity',abs(gravity).max(0),'vel',abs(d(angles)).max(0))
