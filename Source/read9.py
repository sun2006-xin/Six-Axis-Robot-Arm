import cadquery as cq, numpy as np
from pathlib import Path
f=next(Path('Source/rb9/models').glob('*.STEP'))
s=cq.importers.importStep(str(f)).val()
for j,o in enumerate(s.Solids()):
 b=o.BoundingBox()
 print(j,round(o.Volume()),np.round([b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax],2),o.isValid())
 Path('cad9').mkdir(exist_ok=True);o.exportBrep('cad9/%d.brep'%j)
