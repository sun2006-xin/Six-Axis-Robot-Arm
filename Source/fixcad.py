from fit9 import *
def make(m):
 solids=[]
 for tri in m.triangles:
  if np.linalg.norm(np.cross(tri[1]-tri[0],tri[2]-tri[0]))<1e-8:raise ValueError('degenerate')
  solids.append(cq.Face.makeFromWires(cq.Wire.makePolygon([cq.Vector(*p) for p in tri],close=True)))
 shape=cq.Solid.makeSolid(cq.Shell.makeShell(solids))
 assert shape.isValid(),shape.Volume()
 clean=shape.clean()
 return clean if clean.isValid() else shape
Path('Trial').mkdir(exist_ok=True)
for n,m in [('Jaw62',c2),('RackR',rg)]:
 a=make(m);print(n,len(a.Faces()),a.Volume(),m.volume)
 a.exportBrep('Trial/'+n+'.brep');a.exportStep('Trial/B9_'+n+'.step')

n=make(file('100')).translate([50.15,-11,-1.5])
n.exportStep('Trial/B9_Nail.step');n.exportBrep('Trial/Nail.brep')
