"""Offline joint and gripper reference. Units in CAD space are mm and degrees."""
import math, numpy as np, csv
from math import radians, degrees, atan2, acos, cos, sin
from pathlib import Path
P=Path(__file__).resolve().parent
def eye_to_base(uv,d):
 u,v=uv
 return np.array([205+(u-320)*d/600,423-d,(v-240)*d/600])
def camera(p):
 x,y,z=p;d=423-y
 return np.array([320+600*(x-205)/d,240+600*z/d,d])
def detect(rgb,depth):
 mask=(rgb[:,:,0]>160)&(rgb[:,:,1]<100)&(rgb[:,:,2]<110)&(depth>0)
 v,u=np.nonzero(mask)
 if len(v)<120:raise ValueError('STOP: target lost')
 return eye_to_base([u.mean(),v.mean()],np.median(depth[mask]))-[0,20,0]
def target(yaw,r=222):
 return np.array([r*cos(radians(yaw)),-155,-r*sin(radians(yaw))])
def synthetic(p):
 u,v,d=camera(p+[0,20,0]); yy,xx=np.ogrid[:480,:640]
 dx=(xx-u)*d/600;dz=(yy-v)*d/600
 c,ss=p[0]/222,-p[2]/222
 flag=(abs(c*dx-ss*dz)<15)&(abs(ss*dx+c*dz)<12)
 rgb=np.zeros((480,640,3),np.uint8);rgb[flag]=[219,73,57]
 return rgb,flag*d
def inverse(p,pitch=-84):
 x,y,z=p;u=math.hypot(x,z)-178.2*cos(radians(pitch));v=y-178.2*sin(radians(pitch))
 h=math.hypot(u,v)/320
 if h>1:raise ValueError('STOP: unreachable target')
 half=degrees(acos(h));q2=degrees(atan2(v,u))+half
 q=np.array([degrees(atan2(-z,x)),q2,2*half,0,pitch-q2+2*half,0])
 check(q);return q
def check(q):
 if not np.isfinite(q).all() or (q<[-37,48,65,-45,-46,-85]).any() or (q>[37,95,109,45,20,85]).any():raise ValueError('STOP: joint range')
start=target(-24);end=target(24)
estimate=detect(*synthetic(start))
# Quantize the detected tray location to the two indexed fixture datums
if np.linalg.norm(estimate-start)>.6:raise ValueError('STOP: target off station')
pick=inverse(start);place=inverse(end)
home=np.array([0,72,88,0,-31,0.])
def up(q):return q+np.array([0,14,0,0,0,0])
def arc(q):return q+np.array([0,19,-5,7,3,-9])
# 16 s, 24 fps. Payload is attached kinematically between contact and release.
keys=[(0,home,40),(2,up(pick),40),(4,pick,40),(5,pick,24),(7,up(pick),24),(8,arc(home*0+(pick+place)/2),24),(9,up(place),24),(11,place,24),(12,place,40),(14,up(place),40),(16,home,40)]
def state(t):
 for (ta,a,ga),(tb,b,gb) in zip(keys,keys[1:]):
  if t<=tb:
   u=(t-ta)/(tb-ta);w=u**3*(10-15*u+6*u*u)
   q=a+(b-a)*w;g=ga+(gb-ga)*w;check(q)
   return q,g
 raise ValueError('time outside cycle')
if __name__=='__main__':
 print('estimated',estimate,'reference',start,'pick',pick)
 with open(P/'cycle.csv','w',newline='') as f:
  wr=csv.writer(f);wr.writerow('s J1 J2 J3 J4 J5 J6 gap_mm attached'.split())
  for t in np.arange(385)/24:
   q,g=state(t);wr.writerow([t,*q,g,int(5<=t<=11)])
