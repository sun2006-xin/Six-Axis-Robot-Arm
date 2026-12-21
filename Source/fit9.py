from pathlib import Path
import trimesh as tm,numpy as np,csv,cadquery as cq
from trimesh.collision import CollisionManager
dir=Path('Source/rb9/models/parts')
def file(k):return tm.load_mesh(next(dir.glob('*'+k+'*.STL')),process=True)
def geom(i):
 v,f=cq.Shape.importBrep(f'cad9/{i}.brep').tessellate(.02,.08)
 return tm.Trimesh(vertices=[k.toTuple() for k in v],faces=f,process=False)
def clamp(d,j):
 m=file(d)
 m.vertices=(m.vertices[:,[2,0,1]]-[8.001,23,0])*[j,j,1]+[50,0,-1.5]
 return m
def rack(clear):
 m=file('031')
 if clear:
  y=m.vertices[:,1]
  # relieve only the sliding surface, preserve the locking tab
  m.vertices[(y>8.49)&(m.vertices[:,2]<51.1),1]=8.49+(y[(y>8.49)&(m.vertices[:,2]<51.1)]-8.49)*(.46/.86)
  m.vertices[(np.abs(m.vertices[:,0]-2.9)<0.001)&(m.vertices[:,1]>7)&(m.vertices[:,2]<51.1),0]=2.7
  assert m.is_volume

 m.vertices=m.vertices[:,[2,1,0]]*[1,-1,1]+[-3,-4,-1]
 return m
def soup(o):return tm.Trimesh(vertices=o.triangles.reshape(-1,3),faces=np.arange(len(o.faces)*3).reshape(-1,3),process=False)
def M(o):
 m=CollisionManager();m.add_object('a',soup(o));return m
def test(m,k):
 return [m.in_collision_single(soup(k)),round(m.min_distance_single(soup(k)),5)]
cl=clamp('D6.2',1);c2=clamp('D6.2',-1)
ra=rack(False);rg=rack(True)
if __name__=="__main__":
 for c in [cl,c2]:print('rack/clamp',test(M(c),ra),test(M(c),rg))
 rods=[M(geom(i)) for i in [6,23]]
 rows=[]
 for d in ('020','D6.0','D6.1','D6.2','D6.3'):
  c=clamp(d,-1)
  for j,o in enumerate(rods):
   rows.append([d,'rod'+str(j),*test(o,c)])
 for name,rr in [('original',ra),('relief',rg)]:
  b=M(geom(22))
  for g in [84,64,40,24,10,0]:
   a=rr.copy();a.apply_translation([(g-84)/2,0,0]);rows.append([name,'bearing gap '+str(g),*test(b,a)])
 for row in rows:print(row)
 with open('Analysis/fits.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow(['part','vs','overlap','distance_mm']);w.writerows(rows)
