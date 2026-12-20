"""Geometric and static estimates only, SI except for mm and MPa."""
from arm import *
# camera rays to center and PGE fingers
for gap in [17,24,38,43]:
 for side in [-9,9]:
  o=pt(24,0,side)
  v=tcp-o
  ray=C(.1,np.linalg.norm(v),o,v/np.linalg.norm(v))
  hits=[it[1] for k,it in enumerate(instances) if it[0]==6 and geom(k,it,gap).intersect(ray).Volume()>.00001]
  print('sight',gap,side,hits)
# Rectangular cantilever estimate. 14 x 6 mm, force center 35 mm from root.
L=35;I=14*6**3/12
for E in [1000,2000]:
 for F in [6,15]:
  print('E MPa, N, stress MPa, one finger tip deflection mm',E,F,F*L*3/I,F*L**3/(3*E*I))
# friction at each pad required to retain 100 g with factor 2 under assumed 1.5 m/s^2
for f in [3,6,7.5,15]:
 print('normal N/pad, required mu',f,2*.1*(9.80665+1.5)/(2*f))
# rigid tipping moment without a bench fixture, static only
rr=list(csv.DictReader(open('checks.csv')))
x=max(abs(float(r['cx'])) for r in rr);z=max(abs(float(r['cz'])) for r in rr)
print('minimum edge margin X,Z mm',100-x,90-z)
print('min radius, min and max length in mm')
for n in names:
 print(n,*[round(op(float(r[n+s]) for r in rr),2) for op,s in [(min,'_bend'),(min,'_mm'),(max,'_mm')]])
for n in ['PGE','USB']:
 v=[float(r['Trunk_mm'])+float(r[n+'_mm']) for r in rr]
 print('entry to',n,min(v),max(v))
