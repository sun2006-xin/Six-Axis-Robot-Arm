from arm import *
import trimesh as tm
from collections import Counter
def color(c):return cq.Color(*[int(c[j:j+2],16)/255 for j in (0,2,4)])
def addmodel(asm,k,n,o,c):
 asm.add(o,name=f'{k}_{n}',color=color(c))
def stl(o,path):
 b=o.BoundingBox();o=o.translate((-b.xmin,-b.ymin,-b.zmin))
 o.exportStl(str(path),.035,.12)
 m=tm.load_mesh(path,process=True)
 assert m.is_volume,path
