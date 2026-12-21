import cadquery as cq,trimesh as tm,csv
from pathlib import Path
from collections import Counter
root=Path('CAD')
rows=[]
for p in sorted(root.rglob('*')):
 if not p.is_file() or 'Source' in p.parts:continue
 if p.suffix.lower()=='.step':
  s=cq.importers.importStep(str(p)).val();b=s.BoundingBox()
  r=[str(p.relative_to(root)),len(s.Solids()),s.isValid(),*[round(v,4) for v in (b.xlen,b.ylen,b.zlen)]]
 elif p.suffix.lower()=='.stl':
  m=tm.load_mesh(p);r=[str(p.relative_to(root)),'mesh',m.is_volume,*m.extents.round(4)]
 else:continue
 rows.append(r);print(*r,flush=True)
with open('Analysis/models.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['model','bodies','valid','size_x','size_y','size_z']);w.writerows(rows)
print(len(rows),[r for r in rows if not r[2]])
