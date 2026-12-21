"""Straight driver + head approach to a bare link. No adjacent stages or tooling assumed."""
import cadquery as cq, csv
from pathlib import Path
from functools import lru_cache
@lru_cache(None)
def load(n):return cq.importers.importStep(str(next(Path('CAD').glob('*/'+n+'.step')))).val()
# page: side, head radius in model, mm from origin to head seating plane
checks={3:(1,5,-143.5),4:(-1,2.75,-151.5),5:(1,3.5,-90),6:(-1,2.75,-31.5),7:(1,3.5,30),
8:(1,2.75,33),9:(-1,2.75,-36.5),11:(-1,2.25,230.8),12:(1,2.25,288),13:(-1,2.25,-29),
14:(1,2.25,28.2),15:(-1,2.25,360),16:(1,2.25,417.2),22:(1,2.75,426.7),24:(1,2.75,-49)}
with open('Analysis/approach.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['group','part','id','side','radius_mm','overlap_mm3'])
 for row in csv.DictReader(open('Drawings/HoleMap.csv')):
  page=int(row['page'])
  if page not in checks:continue
  n=row['part'];sign,rad,seat=checks[page]
  pt=[float(row['target_u']),float(row['target_v'])]
  i={'XY':2,'XZ':1,'YZ':0}[row['plane']]
  pt.insert(i,seat+sign*.0001)
  direction=[0,0,0];direction[i]=sign
  sweep=cq.Solid.makeCylinder(rad,240,pt,direction)
  vol=load(n).intersect(sweep).Volume()
  assert vol<1e-6,(page,n,row['id'],vol)
  w.writerow([page,n,row['id'],sign,rad,round(vol,6)])
