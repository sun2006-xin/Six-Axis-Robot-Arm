from rigid import *
from itertools import combinations
rows=[]
for g in [79,38,24,8]:
 items=pieces(g);world=[move(x[1],x[3]) for x in items]
 b=[s.BoundingBox() for s in world]
 for i,j in combinations(range(len(world)),2):
  if g!=79 and items[i][4]==items[j][4]:continue
  if all(min(getattr(b[i],a+'max'),getattr(b[j],a+'max'))>max(getattr(b[i],a+'min'),getattr(b[j],a+'min'))+.00001 for a in 'xyz'):
   vol=world[i].intersect(world[j]).Volume()
   if vol>1e-6:rows.append([g,items[i][0],items[j][0],vol]);print(*rows[-1],flush=True)
with open('Analysis/wrist.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['gap','part1','part2','mm3']);w.writerows(rows)
