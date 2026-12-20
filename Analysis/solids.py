from arm import *
from itertools import combinations
for gap in [17,24,43]:
 bodies=[(item[1],geom(k,item,gap)) for k,item in enumerate(instances) if item[0]==6]
 bs=[b.BoundingBox() for n,b in bodies]
 for i,j in combinations(range(len(bs)),2):
  if all(min(getattr(bs[i],a+'max'),getattr(bs[j],a+'max'))>max(getattr(bs[i],a+'min'),getattr(bs[j],a+'min'))+.0001 for a in 'xyz'):
   x=bodies[i][1].intersect(bodies[j][1]).Volume()
   if x>.0001:print('hit',gap,bodies[i][0],bodies[j][0],x)
 print('checked',gap,len(bs))
