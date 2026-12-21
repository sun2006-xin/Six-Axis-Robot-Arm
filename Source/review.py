"""Revision-specific cross-checks for R06.1. Run in repository root or in rebuild output."""
from pathlib import Path
import csv
import numpy as np
import ezdxf
import trimesh as tm

def rows(name):
 with open(name,encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def require(condition,name):
 if not condition:raise ValueError(name)
models=rows('Analysis/models.csv')
require(len(models)==60 and all(r['valid']=='True' for r in models),'model report')
dims={Path(r['model'].replace(chr(92),'/')).stem:np.array([float(r[k]) for k in ['size_x','size_y','size_z']]) for r in models if r['model'].endswith('.step')}
views=sorted(Path('Drawings/Views').glob('*.dxf'))
require(len(views)==23,'view count')
errors=[]
for p in views:
 doc=ezdxf.readfile(p)
 require(doc.units==4 and not doc.audit().has_errors,str(p))
 data=[[] for _ in range(3)]
 for e in doc.modelspace().query('LWPOLYLINE'):
  pts=e.get_points('xy')
  data[round(float(pts[0][0])/280)].extend(pts)
 for i,points in enumerate(data):
  extent=np.ptp(np.array(points),axis=0)
  expected=dims[p.stem][[[0,1],[0,2],[1,2]][i]]
  diff=float(max(abs(extent-expected)))
  require(diff<.002,(p,i,diff))
  errors.append([p.stem,['XY','XZ','YZ'][i],*np.round(expected,5),*np.round(extent,5),round(diff,6)])
with open('Analysis/views.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('part plane step_u step_v dxf_u dxf_v max_error'.split());w.writerows(errors)
holes=rows('Drawings/HoleMap.csv')
require(len(holes)==122 and len({r['page'] for r in holes})==29,'hole count')
def points(page):
 return np.array([[float(r[k]) for k in ('target_u','target_v')] for r in holes if int(r['page'])==page])
for j,k,sign in [(2,3,1),(17,18,-1),(19,20,-1),(21,22,1),(23,24,1),(25,26,1),(28,29,1)]:
 a=points(j)*[1,sign];b=points(k)
 require(len(a)==len(b) and all(sum(np.linalg.norm(b-v,axis=1)<.005)==1 for v in a),(j,k))
for p in Path('CAD').rglob('*.stl'):
 m=tm.load_mesh(p)
 require(m.is_volume and m.body_count==1 and abs(m.bounds[0,2])<.05,p)
require(len(list(Path('CAD').rglob('*.stl')))==32,'STL count')
require(all(float(r['symmetric_difference_mm3'])<.0001 for r in rows('Analysis/plates.csv')),'DXF profiles')
approach=rows('Analysis/approach.csv')
require(len(approach)==67 and all(float(r['overlap_mm3'])<1e-6 for r in approach),'head corridor')
limits=rows('Drawings/Fits.csv')
require(len(limits)==15 and all(float(r['单边余量'])>0 for r in limits),'fit budget')
require(len(rows('Drawings/Pairing.csv'))==14,'pairing')
print('69 views, worst envelope difference %.6f mm. 122 features, 7 mating patterns, 67 head paths, 32 STL checked.'%max(x[-1] for x in errors))
