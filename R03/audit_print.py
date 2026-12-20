"""Geometric preflight, no slicer or material claim."""
import csv
import numpy as np
from pathlib import Path
import trimesh as tm
base=Path(__file__).resolve().parent
rows=[]
for path in sorted((base/'Print').glob('*.stl')):
 m=tm.load_mesh(path,process=True)
 if not m.is_watertight:
  m.merge_vertices(digits_vertex=4)
  m.update_faces(m.nondegenerate_faces())
  m.update_faces(m.unique_faces())
  if not m.is_watertight:raise ValueError(path.name)
  m.export(str(path))
  m=tm.load_mesh(path,process=True)
 rows.append([path.name,m.is_watertight,m.is_winding_consistent,len(m.faces),*m.extents,m.volume])
with open(base/'print_check.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('filename watertight winding triangles X_mm Y_mm Z_mm mm3'.split());w.writerows(rows)
print(len(rows),'unexpected',[(x[0],x[1],x[2]) for x in rows if not (x[1] and x[2] and x[-1]>0)])

