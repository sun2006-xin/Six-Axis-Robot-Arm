"""Offline discrete collision screen. No hardware communication. One segment = 1.5 s."""
from arm import *
import trimesh as tm
from trimesh.collision import CollisionManager
def tube(points,r):
 v=np.diff(points,axis=0);v=v/np.linalg.norm(v,axis=1)[:,None]
 last=np.array([1.,0,0]);rings=[]
 for p,z in zip(points,np.vstack([v,v[-1]])):
  y=np.cross(z,last)
  if np.linalg.norm(y)<1e-4:y=np.cross(z,[0,1,0])
  y/=np.linalg.norm(y);last=np.cross(y,z)
  rings.extend([p+r*(last*math.cos(h*pi/6)+y*math.sin(h*pi/6)) for h in range(12)])
 a=np.arange(0,len(rings)-12);b=np.where(a%12==11,a-11,a+1)
 return tm.Trimesh(vertices=rings,faces=np.vstack([np.c_[a,b,b+12],np.c_[a,b+12,a+12]]),process=False)
from math import pi
def bend(p):
 a=np.diff(p,axis=0);b=a[1:];a=a[:-1]
 norm=lambda v:np.linalg.norm(v,axis=1)
 return min(norm(a)*norm(b)*norm(a+b)/np.maximum(2*norm(np.cross(a,b)),1e-15))
def mesh(s):
 v,f=s.tessellate(.08,.19);return tm.Trimesh(vertices=[x.toTuple() for x in v],faces=f,process=False)
def inv(yaw,h=-146,R=262,b=-74):
 from optimize import ik
 a,e,w=ik(170,150,R,h,b)
 return [yaw,a,e,0,w,0]
def lift(yaw):
 q=inv(yaw);q[1]+=13;return q
way=np.array([[*home,38],[10,74,91,12,-35,18,38],[*lift(-20),38],[*inv(-20),38],[*inv(-20),24],[*lift(-20),24],[*lift(20),24],[*inv(20),24],[*inv(20),38],[*lift(20),38],[-10,74,91,-12,-35,-18,38],[*home,38]])
def point(t):
 i=min(int(t),len(way)-2);u=t-i
 return way[i]+(way[i+1]-way[i])*u**3*(10-15*u+6*u*u)
