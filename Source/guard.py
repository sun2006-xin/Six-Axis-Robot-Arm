"""Offline only. Desk height screening of intermediate poses. Never streams hardware commands."""
import numpy as np,csv,itertools,sys
from pathlib import Path
from scipy.spatial import ConvexHull
file=Path('Analysis/bounds.npz')
def make():
 from rigid import allitems,mesh,fk
 P=[[] for _ in range(7)]
 # Hull of the two extremes bounds translating slides. Include gear and horn sweep cylinder.
 for g in (8,79):
  for i,n,s,a,c in allitems(g):
   if not i:continue
   v=mesh(s).vertices
   P[i].append(v@a[:3,:3].T+a[:3,3])
 P[6].append(np.array(list(itertools.product([473,487],[-11,11],[-11,11]))))
 values={}
 for k in range(1,7):
  p=np.vstack(P[k]);values['L'+str(k)]=p[ConvexHull(p).vertices]
 np.savez(file,**values)
if not file.exists():make()
p=np.load(file);hulls=[p['L'+str(j)] for j in range(1,7)]
axes=np.array([[0,-95,0],[0,0,25],[170,0,-29.5],[282,0,0],[320,0,22.2],[411.2,0,0]],float)
normals=np.array([[0,1,0],[0,0,1],[0,0,-1],[1,0,0],[0,0,1],[1,0,0]],float)
limits=np.array([[-22,22],[62,83],[85,102],[-14,14],[-51,-26],[-19,19]])
def floor(q):
 from scipy.spatial.transform import Rotation
 matrices=Rotation.from_rotvec(np.deg2rad(np.asarray(q))[:,None]*normals).as_matrix()
 row=np.array([0.,1.,0.]);offset=187.;height=999
 for x,r,v in zip(axes,matrices,hulls):
  y=row@r;offset+=(row-y)@x;row=y
  height=min(height,(v@row).min()+offset)
 return height
def check(q,g):
 q=np.array(q,dtype=float)
 if q.shape!=(6,) or not np.isfinite(q).all() or not 8<=g<=79:return 'input'
 if np.any(q<limits[:,0]) or np.any(q>limits[:,1]):return 'angle'
 if floor(q)<15:return 'floor'
 return 'screened'
if __name__=='__main__':
 for name in ['screen','space']:
  with open('Analysis/'+name+'.csv') as f,open('Analysis/'+name+'_guard.csv','w',newline='') as output:
   w=csv.writer(output);w.writerow(['sample','category','floor_envelope_mm','result'])
   for k,r in enumerate(csv.DictReader(f)):
    q=list(map(float,list(r.values())[1:7]));g=float(list(r.values())[7]);res=check(q,g)
    if res=='screened' and (r.get('candidates') or r.get('rigid') or r.get('wire')):res='candidate'
    w.writerow([k,r.get('range','motion'),round(floor(q),5),res])
    if name=='screen':assert res=='screened',(k,q,res)
 print('guarded')
