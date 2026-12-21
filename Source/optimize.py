import numpy as np,math,csv,itertools
from pathlib import Path
Path('Analysis').mkdir(exist_ok=True)
def ik(l,h,r,z,b):
 x=r-232.2*np.cos(np.deg2rad(b));y=z-232.2*np.sin(np.deg2rad(b))
 v=(x*x+y*y-l*l-h*h)/(2*l*h)
 if np.any(abs(v)>=1):return
 e=np.arccos(v);a=np.arctan2(y,x)+np.arctan2(h*np.sin(e),l+h*np.cos(e))
 return np.rad2deg(a),np.rad2deg(e),b-np.rad2deg(a-e)
def rate(l,h,b):
 # matched motion envelope with 13° shoulder lift. Lengths in mm.
 r=np.array([240,262,290,310]);th=np.deg2rad(13)
 q=ik(l,h,r,-146,b)
 if q is None:return
 a,e,w=q
 if min(a)<28 or max(a)+13>110 or min(e)<40 or max(e)>146 or min(w)<-91 or max(w)>6:return
 v=np.linspace(0,th,21)[:,None]
 ta=np.deg2rad(a)+v;tb=ta-np.deg2rad(e);tc=np.deg2rad(b)+v
 x=l*np.cos(ta);y=h*np.cos(tb);z=np.cos(tc)
 # screening lumped masses in kg. Upper link+clamps, elbow, forearm+roll, wrist, tool, object
 m1=.21+(l-160)*.00050;m2=.15+(h-160)*.00076
 f2=(m1*x/2+.349*x+(m2+.262)*(x+.61*y)+.35*(x+y)+.35*(x+y+69*z)+.29*(x+y+165*z)+.10*(x+y+232.2*z))*.00980665
 f3=((m2+.262)*.61*y+.35*y+.35*(y+69*z)+.29*(y+165*z)+.10*(y+232.2*z))*.00980665
 f5=(.35*69+.29*165+.10*232.2)*z*.00980665
 lever=max(abs(f2).max()/24,abs(f3).max()/8,abs(f5).max()/2.5)
 sigma=np.min(np.sin(np.deg2rad(e)))
 score=lever+.25*(1-sigma)+.0008*(l+h-320)+.004*abs(b+74)
 return [l,h,b,round(l+h+232.2,2),*np.round([a[1],e[1],w[1],abs(f2).max(),abs(f3).max(),abs(f5).max(),sigma,score],6)]
if __name__=='__main__':
 rows=sorted([v for l,h,b in itertools.product(range(140,201,5),range(150,191,5),range(-82,-63,2)) if l+h>=320 and (v:=rate(l,h,b))],key=lambda r:r[-1])
 print('candidates',len(rows),'base',rate(160,160,-74),'top',rows[:3])
 with open('Analysis/reach.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow('L1 L2 pitch reach J2 J3 J5 peakT2 peakT3 peakT5 minSinJ3 score'.split());w.writerows(rows)
